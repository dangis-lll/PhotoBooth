from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel
from PyQt6.QtGui import QPixmap, QFont
from PyQt6.QtCore import Qt


class ComposePage(QWidget):
    def __init__(self, on_print, on_retake):
        super().__init__()
        self.on_print = on_print
        self.on_retake = on_retake

        self.setStyleSheet("background-color: #1a1a2e;")

        root = QVBoxLayout(self)
        root.setContentsMargins(20, 20, 20, 20)

        title = QLabel("Preview")
        title.setFont(QFont("Arial", 32, QFont.Weight.Bold))
        title.setStyleSheet("color: white;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(title)

        self._preview_label = QLabel()
        self._preview_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._preview_label.setStyleSheet("border: 2px solid #0f3460; border-radius: 10px;")
        root.addWidget(self._preview_label, stretch=1)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(20)

        btn_retake = QPushButton("Retake")
        btn_retake.setFont(QFont("Arial", 20, QFont.Weight.Bold))
        btn_retake.setFixedSize(250, 80)
        btn_retake.setStyleSheet("""
            QPushButton {
                background-color: #0f3460; color: white;
                border: none; border-radius: 15px;
            }
            QPushButton:hover { background-color: #1a4a7a; }
            QPushButton:pressed { background-color: #0a2440; }
        """)
        btn_retake.clicked.connect(on_retake)
        btn_row.addWidget(btn_retake)

        btn_print = QPushButton("Print")
        btn_print.setFont(QFont("Arial", 20, QFont.Weight.Bold))
        btn_print.setFixedSize(250, 80)
        btn_print.setStyleSheet("""
            QPushButton {
                background-color: #4ecca3; color: #1a1a2e;
                border: none; border-radius: 15px;
            }
            QPushButton:hover { background-color: #6eddb8; }
            QPushButton:pressed { background-color: #3a9a7c; }
        """)
        btn_print.clicked.connect(on_print)
        btn_row.addWidget(btn_print)

        btn_row.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addLayout(btn_row)

    def load(self, image_path: str):
        pix = QPixmap(image_path)
        target_w = self.width() - 80 if self.width() > 200 else 800
        target_h = self.height() - 200 if self.height() > 200 else 1200
        scaled = pix.scaled(
            target_w, target_h,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )
        self._preview_label.setPixmap(scaled)
