from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QFont
from app.printer import print_image
import logging

log = logging.getLogger(__name__)


class PrintWorker(QThread):
    done = pyqtSignal(bool, str)  # success, message

    def __init__(self, image_path: str, printer_name: str | None = None):
        super().__init__()
        self.image_path = image_path
        self.printer_name = printer_name

    def run(self):
        try:
            print_image(self.image_path, self.printer_name)
            self.done.emit(True, "Print complete!")
        except Exception as e:
            log.exception("Print failed")
            self.done.emit(False, str(e))


class PrintPage(QWidget):
    def __init__(self, on_done):
        super().__init__()
        self.on_done = on_done
        self._worker = None

        self.setStyleSheet("background-color: #1a1a2e;")

        root = QVBoxLayout(self)
        root.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self._status_label = QLabel("Printing...")
        self._status_label.setFont(QFont("Arial", 32, QFont.Weight.Bold))
        self._status_label.setStyleSheet("color: white;")
        self._status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(self._status_label)

        self._detail_label = QLabel("Sending to printer...")
        self._detail_label.setFont(QFont("Arial", 16))
        self._detail_label.setStyleSheet("color: #aaa;")
        self._detail_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(self._detail_label)

        self._done_btn = QPushButton("Done — Back to Start")
        self._done_btn.setFont(QFont("Arial", 20, QFont.Weight.Bold))
        self._done_btn.setFixedSize(350, 80)
        self._done_btn.setStyleSheet("""
            QPushButton {
                background-color: #4ecca3; color: #1a1a2e;
                border: none; border-radius: 15px;
            }
            QPushButton:hover { background-color: #6eddb8; }
        """)
        self._done_btn.clicked.connect(on_done)
        self._done_btn.setVisible(False)
        root.addWidget(self._done_btn, alignment=Qt.AlignmentFlag.AlignCenter)

    def start_print(self, image_path: str, printer_name: str | None = None):
        self._status_label.setText("Printing...")
        self._detail_label.setText("Sending to printer...")
        self._done_btn.setVisible(False)
        self._worker = PrintWorker(image_path, printer_name)
        self._worker.done.connect(self._on_print_done)
        self._worker.start()

    def _on_print_done(self, success: bool, message: str):
        if success:
            self._status_label.setText("Done!")
            self._status_label.setStyleSheet("color: #4ecca3;")
        else:
            self._status_label.setText("Print Failed")
            self._status_label.setStyleSheet("color: #e94560;")
        self._detail_label.setText(message)
        self._done_btn.setVisible(True)
