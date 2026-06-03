from PyQt6.QtWidgets import QWidget, QLabel, QVBoxLayout, QPushButton
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont, QPixmap
import logging

log = logging.getLogger(__name__)


class IdlePage(QWidget):
    def __init__(self, on_start, camera_client=None):
        super().__init__()
        self.on_start = on_start
        self.camera = camera_client
        self._liveview_timer = QTimer()
        self._liveview_label = None
        self._status_label = None
        self._init_ui()

    def _init_ui(self):
        self.setStyleSheet("background-color: #1a1a2e;")
        root = QVBoxLayout(self)
        root.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Title
        title = QLabel("PHOTO BOOTH")
        title.setFont(QFont("Arial", 48, QFont.Weight.Bold))
        title.setStyleSheet("color: #e94560;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(title)

        # LiveView or placeholder
        self._liveview_label = QLabel()
        self._liveview_label.setFixedSize(640, 480)
        self._liveview_label.setStyleSheet(
            "background-color: #16213e; border: 2px solid #0f3460; border-radius: 10px;"
        )
        self._liveview_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._liveview_label.setText("No camera feed")
        self._liveview_label.setFont(QFont("Arial", 16))
        root.addWidget(self._liveview_label, alignment=Qt.AlignmentFlag.AlignCenter)

        # Status
        self._status_label = QLabel("Checking camera...")
        self._status_label.setFont(QFont("Arial", 14))
        self._status_label.setStyleSheet("color: #aaa;")
        self._status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(self._status_label)

        # Start button
        btn = QPushButton("START")
        btn.setFont(QFont("Arial", 36, QFont.Weight.Bold))
        btn.setFixedSize(400, 120)
        btn.setStyleSheet("""
            QPushButton {
                background-color: #e94560; color: white;
                border: none; border-radius: 20px;
            }
            QPushButton:hover { background-color: #ff6b81; }
            QPushButton:pressed { background-color: #c23152; }
        """)
        btn.clicked.connect(self.on_start)
        root.addWidget(btn, alignment=Qt.AlignmentFlag.AlignCenter)

        # LiveView timer
        self._liveview_timer.setInterval(100)  # 10fps
        self._liveview_timer.timeout.connect(self._refresh_liveview)

    def _refresh_liveview(self):
        if self.camera and self.camera.is_connected():
            try:
                data = self.camera.get_liveview_frame()
                pix = QPixmap()
                pix.loadFromData(data)
                self._liveview_label.setPixmap(pix.scaled(
                    640, 480, Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation))
            except Exception:
                pass

    def on_enter(self):
        if self.camera:
            connected = self.camera.is_connected()
            self._status_label.setText(
                "Camera connected" if connected else "Camera not connected"
            )
            self._status_label.setStyleSheet(
                "color: #4ecca3;" if connected else "color: #e94560;"
            )
            if connected:
                self._liveview_timer.start()
            else:
                self._liveview_timer.stop()
        else:
            self._status_label.setText("No camera configured")
            self._status_label.setStyleSheet("color: #e94560;")

    def on_leave(self):
        self._liveview_timer.stop()
