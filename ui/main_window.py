import json
import os
import uuid
import logging
from pathlib import Path

from PyQt6.QtWidgets import QMainWindow, QStackedWidget
from PyQt6.QtCore import Qt

from app.state import AppState, Session
from app.camera import CameraClient
from app.composer import compose
from ui.page_idle import IdlePage
from ui.page_template import TemplatePage
from ui.page_countdown import CountdownPage
from ui.page_review import ReviewPage
from ui.page_compose import ComposePage
from ui.page_print import PrintPage

log = logging.getLogger(__name__)

CONFIG_PATH = Path(__file__).parent.parent / "config.json"


def _load_config():
    if CONFIG_PATH.exists():
        return json.loads(CONFIG_PATH.read_text())
    return {}


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        config = _load_config()

        countdown = config.get("countdown_seconds", 3)
        output_dir = config.get("output_dir", "output")
        wrapper_url = config.get("camera_wrapper_url", "http://localhost:8765")
        fullscreen = config.get("fullscreen", True)
        win_w = config.get("window_width", 1080)
        win_h = config.get("window_height", 1920)
        printer = config.get("printer_name", None)

        self.countdown_seconds = countdown
        self.output_dir = Path(output_dir)
        self.printer_name = printer

        self.camera = CameraClient(wrapper_url)
        self._session = Session()

        self.setWindowTitle("Photo Booth")
        self.resize(win_w, win_h)

        if fullscreen:
            self.showFullScreen()

        # Stack of pages
        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        # Build pages
        self.page_idle = IdlePage(
            on_start=self._go_template, camera_client=self.camera
        )
        self.page_template = TemplatePage(
            on_select=self._start_session, on_back=self._go_idle
        )
        self.page_countdown = CountdownPage(
            countdown, on_shoot=self._do_capture
        )
        self.page_review = ReviewPage(
            on_confirm=self._confirm_photos, on_retake=self._retake
        )
        self.page_compose = ComposePage(
            on_print=self._go_print, on_retake=self._retake
        )
        self.page_print = PrintPage(on_done=self._go_idle)

        for page in [self.page_idle, self.page_template, self.page_countdown,
                     self.page_review, self.page_compose, self.page_print]:
            self.stack.addWidget(page)

        self._go_idle()

    # ── State Transitions ──────────────────────────────────────

    def _go_idle(self):
        self._session = Session()
        self.stack.setCurrentWidget(self.page_idle)
        self.page_idle.on_enter()

    def _go_template(self):
        self.page_idle.on_leave()
        self.stack.setCurrentWidget(self.page_template)

    def _retake(self):
        """Go back to template selection to restart."""
        self._session = Session()
        self.stack.setCurrentWidget(self.page_template)

    def _start_session(self, template_name: str, shot_count: int):
        self._session = Session()
        self._session.template_name = template_name
        self._shot_count = shot_count
        self._shot_index = 0
        self._shoot_next()

    def _shoot_next(self):
        self._shot_index += 1
        self.page_countdown.total_shots = self._shot_count
        self.stack.setCurrentWidget(self.page_countdown)
        self.page_countdown.start(self._shot_index)

    def _do_capture(self):
        log.info("Capturing...")
        self.output_dir.mkdir(parents=True, exist_ok=True)
        try:
            path = self.camera.capture(str(self.output_dir))
            self._session.photos.append(path)
            log.info(f"Captured: {path}")
        except Exception as e:
            if self._shot_index == 1:
                log.warning(
                    "Camera wrapper not reachable at %s — using test images. "
                    "Start wrapper.exe or check config.json",
                    self.camera.base_url,
                )
            placeholder = str(
                self.output_dir / f"placeholder_{self._shot_index}.jpg"
            )
            from PIL import Image, ImageDraw

            colors = [(0xe9, 0x45, 0x60), (0x4e, 0xcc, 0xa3),
                      (0x16, 0x21, 0x3e), (0x0f, 0x34, 0x60)]
            c = colors[(self._shot_index - 1) % len(colors)]
            img = Image.new("RGB", (800, 600), c)
            draw = ImageDraw.Draw(img)
            draw.text((400, 280), f"Photo {self._shot_index}",
                      fill="white", anchor="mm")
            img.save(placeholder)
            self._session.photos.append(placeholder)

        if len(self._session.photos) < self._shot_count:
            self._shoot_next()
        elif self._shot_count == 1:
            # Single photo: skip review, go straight to compose
            self._confirm_photos(self._session.photos)
        else:
            self._go_review()

    def _go_review(self):
        self.page_review.load_photos(self._session.photos)
        self.stack.setCurrentWidget(self.page_review)

    def _confirm_photos(self, selected: list[str]):
        self._session.selected = selected
        output_path = str(
            self.output_dir / f"composed_{uuid.uuid4().hex[:8]}.jpg"
        )
        compose(selected, self._session.template_name, output_path)
        self._session.composed_path = output_path
        self.page_compose.load(output_path)
        self.stack.setCurrentWidget(self.page_compose)

    def _go_print(self):
        self.stack.setCurrentWidget(self.page_print)
        self.page_print.start_print(
            self._session.composed_path, self.printer_name
        )

    # ── Keyboard shortcuts ────────────────────────────────────

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.showNormal() if self.isFullScreen() else None
        elif event.key() == Qt.Key.Key_F11:
            self.showFullScreen()
        super().keyPressEvent(event)
