// Photo Booth CrSDK HTTP Wrapper
// Build: cmake -B build && cmake --build build --config Release
#include <chrono>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <future>
#include <iostream>
#include <mutex>
#include <stdexcept>
#include <string>
#include <thread>
#include <vector>
#include <filesystem>

namespace fs = std::filesystem;

#include "CRSDK/CameraRemote_SDK.h"
#include "CRSDK/IDeviceCallback.h"
#include "httplib.h"

// ── Globals ─────────────────────────────────────────────────────

bool  g_connected = false;
int64_t g_deviceHandle = 0;
std::string g_modelId;
std::string g_lastDownloadedPath;

std::mutex g_mutex;
std::promise<void>* g_eventPromise = nullptr;
std::promise<std::string>* g_downloadPromise = nullptr;

// ── Helpers ─────────────────────────────────────────────────────

static std::string jsonEscape(const std::string& s) {
    std::string out;
    for (char c : s) {
        if (c == '"') out += "\\\"";
        else if (c == '\\') out += "\\\\";
        else if (c == '\n') out += "\\n";
        else out += c;
    }
    return out;
}

static std::string modelId(const SCRSDK::ICrCameraObjectInfo* info) {
    std::string id;
    if (std::string(info->GetConnectionTypeName()) == "IP")
        id = info->GetMACAddressChar();
    else
        id = (char*)info->GetId();
    return std::string(info->GetModel()) + " (" + id + ")";
}

// ── Device Callback ─────────────────────────────────────────────

class DeviceCallback : public SCRSDK::IDeviceCallback {
public:
    void OnConnected(SCRSDK::DeviceConnectionVersioin) override {
        std::cout << "Connected: " << g_modelId << std::endl;
        g_connected = true;
        std::lock_guard<std::mutex> lk(g_mutex);
        if (g_eventPromise) { g_eventPromise->set_value(); g_eventPromise = nullptr; }
    }
    void OnError(CrInt32u error) override {
        fprintf(stderr, "Connection error: 0x%x\n", error);
        std::lock_guard<std::mutex> lk(g_mutex);
        if (g_eventPromise) {
            g_eventPromise->set_exception(
                std::make_exception_ptr(std::runtime_error("error")));
            g_eventPromise = nullptr;
        }
    }
    void OnDisconnected(CrInt32u) override {
        std::cout << "Disconnected: " << g_modelId << std::endl;
        g_connected = false;
        std::lock_guard<std::mutex> lk(g_mutex);
        if (g_eventPromise) { g_eventPromise->set_value(); g_eventPromise = nullptr; }
    }
    void OnCompleteDownload(CrChar* filename, CrInt32u) override {
        g_lastDownloadedPath = filename;
        std::cout << "Downloaded: " << filename << std::endl;
        std::lock_guard<std::mutex> lk(g_mutex);
        if (g_downloadPromise) {
            g_downloadPromise->set_value(filename);
            g_downloadPromise = nullptr;
        }
    }
    void OnNotifyContentsTransfer(CrInt32u, SCRSDK::CrContentHandle, CrChar*) override {}
    void OnWarning(CrInt32u warning) override {
        if (warning == SCRSDK::CrWarning_Connect_Reconnecting) {
            std::cout << "Reconnecting..." << std::endl;
            return;
        }
        fprintf(stderr, "OnWarning: 0x%x\n", warning);
    }
    void OnWarningExt(CrInt32u, CrInt32, CrInt32, CrInt32) override {}
    void OnLvPropertyChanged() override {}
    void OnLvPropertyChangedCodes(CrInt32u, CrInt32u*) override {}
    void OnPropertyChanged() override {}
    void OnPropertyChangedCodes(CrInt32u, CrInt32u*) override {}
};

// ── Camera Operations ───────────────────────────────────────────

bool doConnect() {
    SCRSDK::ICrEnumCameraObjectInfo* enumInfo = nullptr;
    SCRSDK::CrError err = SCRSDK::EnumCameraObjects(&enumInfo, 3);
    if (err || !enumInfo || enumInfo->GetCount() == 0) {
        fprintf(stderr, "No camera found.\n");
        if (enumInfo) enumInfo->Release();
        return false;
    }

    auto* info = (SCRSDK::ICrCameraObjectInfo*)enumInfo->GetCameraObjectInfo(0);
    g_modelId = modelId(info);
    std::cout << "Found: " << g_modelId << std::endl;

    static DeviceCallback cb;

    if (info->GetSSHsupport() == SCRSDK::CrSSHsupport_ON) {
        fprintf(stderr, "SSH not supported in booth mode.\n");
        enumInfo->Release();
        return false;
    }

    std::promise<void> p;
    std::future<void> f = p.get_future();
    { std::lock_guard<std::mutex> lk(g_mutex); g_eventPromise = &p; }

    err = SCRSDK::Connect(info, &cb, &g_deviceHandle,
        SCRSDK::CrSdkControlMode_Remote, SCRSDK::CrReconnecting_ON,
        "", "", "", 0);
    enumInfo->Release();

    if (err) { fprintf(stderr, "Connect error: 0x%x\n", err); return false; }
    try { f.get(); }
    catch (...) { fprintf(stderr, "Connection failed.\n"); return false; }

    std::this_thread::sleep_for(std::chrono::milliseconds(500));
    return true;
}

void doDisconnect() {
    if (!g_connected) return;
    std::promise<void> p;
    std::future<void> f = p.get_future();
    { std::lock_guard<std::mutex> lk(g_mutex); g_eventPromise = &p; }
    SCRSDK::Disconnect(g_deviceHandle);
    f.wait_for(std::chrono::milliseconds(3000));
    SCRSDK::ReleaseDevice(g_deviceHandle);
    g_deviceHandle = 0;
    g_connected = false;
}

bool doCapture(const std::string& saveDir) {
    if (!g_connected) return false;

    SCRSDK::CrError err = SCRSDK::SetSaveInfo(g_deviceHandle,
        const_cast<char*>(saveDir.c_str()),
        const_cast<char*>("BOOTH"),
        SCRSDK::CrSETSAVEINFO_AUTO_NUMBER);
    if (err) { fprintf(stderr, "SetSaveInfo: 0x%x\n", err); return false; }

    std::promise<std::string> dp;
    std::future<std::string> df = dp.get_future();
    { std::lock_guard<std::mutex> lk(g_mutex); g_downloadPromise = &dp; }

    err = SCRSDK::SendCommand(g_deviceHandle,
        SCRSDK::CrCommandId_S1andRelease, SCRSDK::CrCommandParam_Down);
    if (err) { fprintf(stderr, "Shutter: 0x%x\n", err); return false; }
    std::this_thread::sleep_for(std::chrono::milliseconds(35));
    SCRSDK::SendCommand(g_deviceHandle,
        SCRSDK::CrCommandId_S1andRelease, SCRSDK::CrCommandParam_Up);

    auto status = df.wait_for(std::chrono::seconds(30));
    if (status == std::future_status::timeout) {
        fprintf(stderr, "Download timeout.\n");
        return false;
    }
    try { g_lastDownloadedPath = df.get(); return true; }
    catch (...) { fprintf(stderr, "Download failed.\n"); return false; }
}

bool doGetLiveview(std::vector<CrInt8u>& jpeg) {
    if (!g_connected) return false;

    SCRSDK::CrLiveViewProperty* lvProp = nullptr;
    CrInt32 num = 0;
    SCRSDK::GetLiveViewProperties(g_deviceHandle, &lvProp, &num);
    if (lvProp) SCRSDK::ReleaseLiveViewProperties(g_deviceHandle, lvProp);

    SCRSDK::CrImageInfo imgInfo;
    if (SCRSDK::GetLiveViewImageInfo(g_deviceHandle, &imgInfo)) return false;

    CrInt32u bufSize = imgInfo.GetBufferSize();
    if (bufSize <= 0) return false;

    auto* buf = new (std::nothrow) CrInt8u[bufSize];
    if (!buf) return false;

    SCRSDK::CrImageDataBlock imgData;
    imgData.SetData(buf);
    imgData.SetSize(bufSize);

    bool ok = false;
    if (SCRSDK::GetLiveViewImage(g_deviceHandle, &imgData) == SCRSDK::CrError_None
        && imgData.GetImageSize() > 0) {
        jpeg.assign(imgData.GetImageData(),
                    imgData.GetImageData() + imgData.GetImageSize());
        ok = true;
    }
    delete[] buf;
    return ok;
}

// ── HTTP Server ─────────────────────────────────────────────────

int main(int argc, char* argv[]) {
    int port = 8765;
    if (argc >= 2) { try { port = std::stoi(argv[1]); } catch (...) {} }

    std::cout << "Photo Booth CrSDK Wrapper v1.0\n";

    if (!SCRSDK::Init()) {
        fprintf(stderr, "SDK Init failed.\n");
        return 1;
    }

    std::cout << "Connecting to camera...\n";
    bool cameraOk = doConnect();
    if (!cameraOk)
        std::cout << "Running without camera.\n";

    httplib::Server svr;

    svr.Get("/status", [](const httplib::Request&, httplib::Response& res) {
        res.set_content(g_connected
            ? "{\"connected\":true}" : "{\"connected\":false}",
            "application/json");
    });

    svr.Post("/capture", [](const httplib::Request& req, httplib::Response& res) {
        if (!g_connected) {
            res.status = 503;
            res.set_content("{\"error\":\"Camera not connected\"}", "application/json");
            return;
        }

        std::string saveDir = "output";
        auto pos = req.body.find("\"save_dir\"");
        if (pos != std::string::npos) {
            auto start = req.body.find('"', pos + 10);
            if (start != std::string::npos) {
                auto end = req.body.find('"', start + 1);
                if (end != std::string::npos)
                    saveDir = req.body.substr(start + 1, end - start - 1);
            }
        }

        std::error_code ec;
        fs::create_directories(saveDir, ec);

        if (doCapture(saveDir)) {
            std::string path = g_lastDownloadedPath;
            for (auto& c : path) if (c == '\\') c = '/';
            res.set_content("{\"path\":\"" + jsonEscape(path) + "\"}", "application/json");
        } else {
            res.status = 500;
            res.set_content("{\"error\":\"Capture failed\"}", "application/json");
        }
    });

    svr.Get("/liveview", [](const httplib::Request&, httplib::Response& res) {
        if (!g_connected) {
            res.status = 503;
            res.set_content("Camera not connected", "text/plain");
            return;
        }
        std::vector<CrInt8u> jpeg;
        if (doGetLiveview(jpeg)) {
            res.set_content(
                std::string((char*)jpeg.data(), jpeg.size()),
                "image/jpeg");
        } else {
            res.status = 500;
            res.set_content("LiveView failed", "text/plain");
        }
    });

    svr.Options(R"(.*)", [](const httplib::Request&, httplib::Response& res) {
        res.set_header("Access-Control-Allow-Origin", "*");
        res.set_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS");
        res.set_header("Access-Control-Allow-Headers", "Content-Type");
        res.status = 204;
    });

    std::cout << "\nWrapper ready: http://127.0.0.1:" << port << "\n";
    std::cout << "  GET  /status   - connection status\n";
    std::cout << "  POST /capture  - trigger photo\n";
    std::cout << "  GET  /liveview - live view JPEG\n\n";

    svr.listen("127.0.0.1", port);

    doDisconnect();
    SCRSDK::Release();
    return 0;
}
