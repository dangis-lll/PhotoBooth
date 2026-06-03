from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QLabel, QCheckBox, QScrollArea
)
from PyQt6.QtGui import QPixmap, QFont
from PyQt6.QtCore import Qt


class ReviewPage(QWidget):
    def __init__(self, on_confirm, on_retake):
        super().__init__()
        self.on_confirm = on_confirm
        self.on_retake = on_retake
        self.checkboxes: list[tuple[QCheckBox, str]] = []

        self.setStyleSheet("background-color: #1a1a2e;")

        root = QVBoxLayout(self)
        root.setContentsMargins(20, 20, 20, 20)

        # Title
        title = QLabel("Select Photos")
        title.setFont(QFont("Arial", 32, QFont.Weight.Bold))
        title.setStyleSheet("color: white;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(title)

        hint = QLabel("Check the photos you want to use")
        hint.setFont(QFont("Arial", 16))
        hint.setStyleSheet("color: #aaa;")
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(hint)

        # Scrollable photo area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        self._photo_container = QWidget()
        self._photo_row = QHBoxLayout(self._photo_container)
        self._photo_row.setSpacing(15)
        scroll.setWidget(self._photo_container)
        root.addWidget(scroll, stretch=1)

        # Buttons
        btn_row = QHBoxLayout()
        btn_row.setSpacing(20)

        btn_retake = QPushButton("Retake All")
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

        btn_confirm = QPushButton("Use Selected")
        btn_confirm.setFont(QFont("Arial", 20, QFont.Weight.Bold))
        btn_confirm.setFixedSize(250, 80)
        btn_confirm.setStyleSheet("""
            QPushButton {
                background-color: #e94560; color: white;
                border: none; border-radius: 15px;
            }
            QPushButton:hover { background-color: #ff6b81; }
            QPushButton:pressed { background-color: #c23152; }
        """)
        btn_confirm.clicked.connect(self._confirm)
        btn_row.addWidget(btn_confirm)

        btn_row.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addLayout(btn_row)

    def load_photos(self, paths: list[str]):
        while self._photo_row.count():
            item = self._photo_row.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self.checkboxes.clear()

        for path in paths:
            col = QVBoxLayout()
            col.setSpacing(8)

            thumb = QLabel()
            pix = QPixmap(path).scaled(
                300, 300,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            thumb.setPixmap(pix)
            thumb.setFixedSize(310, 310)
            thumb.setAlignment(Qt.AlignmentFlag.AlignCenter)
            thumb.setStyleSheet("border: 2px solid #0f3460; border-radius: 10px;")

            cb = QCheckBox("Use")
            cb.setChecked(True)
            cb.setFont(QFont("Arial", 16))
            cb.setStyleSheet("color: white; spacing: 8px;")

            col.addWidget(thumb)
            col.addWidget(cb, alignment=Qt.AlignmentFlag.AlignCenter)
            col.setAlignment(Qt.AlignmentFlag.AlignCenter)

            wrapper = QWidget()
            wrapper.setLayout(col)
            self._photo_row.addWidget(wrapper)
            self.checkboxes.append((cb, path))

    def _confirm(self):
        selected = [path for cb, path in self.checkboxes if cb.isChecked()]
        if selected:
            self.on_confirm(selected)
