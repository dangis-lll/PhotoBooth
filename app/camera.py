import requests
import json
import logging

log = logging.getLogger(__name__)


class CameraClient:
    def __init__(self, base_url: str = "http://localhost:8765", timeout: float = 15.0):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def _get(self, path: str):
        return requests.get(f"{self.base_url}{path}", timeout=self.timeout)

    def _post(self, path: str, data: dict | None = None):
        return requests.post(
            f"{self.base_url}{path}",
            json=data or {},
            timeout=self.timeout,
        )

    def is_connected(self) -> bool:
        try:
            r = self._get("/status")
            return r.json().get("connected", False)
        except Exception:
            return False

    def capture(self, save_dir: str) -> str:
        r = self._post("/capture", {"save_dir": save_dir})
        r.raise_for_status()
        return r.json()["path"]

    def get_liveview_frame(self) -> bytes:
        r = self._get("/liveview")
        r.raise_for_status()
        return r.content
