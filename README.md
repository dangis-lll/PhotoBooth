# Photo Booth

Windows 原生拍照亭应用，基于 PyQt6 + Sony CrSDK。

## 功能

- 连接 Sony 相机，LiveView 实时预览
- 倒计时拍照，支持 2x2 四宫格 / 单张 两种模板
- 拍后选片、Pillow 拼图、Windows 打印机输出

## 流程

```
待机 → 选模板 → 倒计时 → 拍照 → 选片 → 拼图预览 → 打印
```

## 项目结构

```
photobooth/
├── main.py                 # 入口
├── config.json             # 配置
├── app/
│   ├── state.py            # 状态机
│   ├── camera.py           # 相机 HTTP 客户端
│   ├── composer.py         # 拼图逻辑
│   └── printer.py          # 打印封装
├── ui/
│   ├── main_window.py      # 主窗口 & 流程控制
│   ├── page_idle.py        # 待机页 (LiveView)
│   ├── page_template.py    # 模板选择页
│   ├── page_countdown.py   # 倒计时页
│   ├── page_review.py      # 选片页
│   ├── page_compose.py     # 拼图预览页
│   └── page_print.py       # 打印页
├── templates/              # 拼图模板 JSON
├── camera_wrapper/         # CrSDK C++ HTTP Wrapper
└── output/                 # 图片输出
```

## 环境

- Windows 10/11
- [conda](https://docs.conda.io/) 环境 `pt`
- Visual Studio 2022（编译 wrapper 用）

## 安装

```bash
conda activate pt
pip install PyQt6 Pillow pywin32 requests
```

## 编译 CrSDK Wrapper

```bash
cd camera_wrapper
cmake -B build -G "Visual Studio 17 2022" -A x64
cmake --build build --config Release
```

编译产物在 `camera_wrapper/build/Release/wrapper.exe`。

## 运行

```bash
# 终端 1：启动相机 wrapper（需插入 Sony 相机）
cd camera_wrapper\build\Release
wrapper.exe

# 终端 2：启动主程序
conda activate pt
python main.py
```

没有相机时也可启动主程序，会自动用占位图走通完整流程。

## 配置

`config.json`：

| 字段 | 说明 | 默认值 |
|------|------|--------|
| `camera_wrapper_url` | wrapper 地址 | `http://localhost:8765` |
| `countdown_seconds` | 倒计时秒数 | `3` |
| `output_dir` | 图片输出目录 | `output` |
| `printer_name` | 打印机名（null=默认） | `null` |
| `fullscreen` | 全屏模式 | `true` |
| `window_width` / `window_height` | 窗口尺寸 | `1080` / `1920` |

## 快捷键

| 键 | 功能 |
|----|------|
| `F11` | 全屏 |
| `Esc` | 退出全屏 |
