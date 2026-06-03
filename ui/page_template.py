from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel
from PyQt6.QtGui import QFont
from PyQt6.QtCore import Qt


class TemplatePage(QWidget):
    def __init__(self, on_select, on_back):
        super().__init__()
        self.on_select = on_select
        self.on_back = on_back
        self._init_ui()

    def _init_ui(self):
        self.setStyleSheet("background-color: #1a1a2e;")

        root = QVBoxLayout(self)
        root.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.setSpacing(30)

        title = QLabel("Select Layout")
        title.setFont(QFont("Arial", 40, QFont.Weight.Bold))
        title.setStyleSheet("color: white;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(title)

        # Template buttons row
        btn_row = QHBoxLayout()
        btn_row.setSpacing(40)
        btn_row.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # 2x2 option
        grid_btn = self._make_template_btn(
            "2x2 Grid",
            "⬛⬛\n⬛⬛",
            "Four photos in a square grid",
        )
        grid_btn.clicked.connect(lambda: self.on_select("2x2", 4))
        btn_row.addWidget(grid_btn)

        # Single option
        single_btn = self._make_template_btn(
            "Single",
            "⬛",
            "One large photo",
        )
        single_btn.clicked.connect(lambda: self.on_select("1x1", 1))
        btn_row.addWidget(single_btn)

        root.addLayout(btn_row)

        # Back button
        back_btn = QPushButton("Back")
        back_btn.setFont(QFont("Arial", 16))
        back_btn.setFixedSize(150, 50)
        back_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent; color: #aaa;
                border: 1px solid #555; border-radius: 10px;
            }
            QPushButton:hover { color: white; border-color: #aaa; }
        """)
        back_btn.clicked.connect(self.on_back)
        root.addWidget(back_btn, alignment=Qt.AlignmentFlag.AlignCenter)

    def _make_template_btn(self, name: str, icon: str, desc: str) -> QPushButton:
        btn = QPushButton()
        btn.setFixedSize(280, 360)
        text = f"{icon}\n\n{name}"
        btn.setText(text)
        btn.setFont(QFont("Arial", 20, QFont.Weight.Bold))
        btn.setStyleSheet("""
            QPushButton {
                background-color: #16213e; color: white;
                border: 3px solid #0f3460; border-radius: 20px;
                white-space: pre;
            }
            QPushButton:hover {
                background-color: #1a2f50; border-color: #e94560;
            }
            QPushButton:pressed {
                background-color: #0f3460;
            }
        """)
        return btn
