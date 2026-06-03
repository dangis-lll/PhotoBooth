from PyQt6.QtWidgets import QWidget, QLabel, QVBoxLayout
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont


class CountdownPage(QWidget):
    def __init__(self, seconds: int, on_shoot, shot_number: int = 1, total_shots: int = 4):
        super().__init__()
        self.seconds = seconds
        self.on_shoot = on_shoot
        self.shot_number = shot_number
        self.total_shots = total_shots
        self._remaining = seconds

        self.setStyleSheet("background-color: #1a1a2e;")

        root = QVBoxLayout(self)
        root.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # "Get Ready" / shot indicator
        self._info_label = QLabel(
            f"Photo {shot_number} of {total_shots}"
        )
        self._info_label.setFont(QFont("Arial", 24))
        self._info_label.setStyleSheet("color: #aaa;")
        self._info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(self._info_label)

        # Countdown number
        self.label = QLabel(str(seconds))
        self.label.setFont(QFont("Arial", 220, QFont.Weight.Bold))
        self.label.setStyleSheet("color: #e94560;")
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(self.label)

        self.timer = QTimer()
        self.timer.setInterval(1000)
        self.timer.timeout.connect(self._tick)

    def start(self, shot_number: int = 1):
        self.shot_number = shot_number
        self._remaining = self.seconds
        self._info_label.setText(f"Photo {shot_number} of {self.total_shots}")
        self.label.setText(str(self._remaining))
        self.timer.start()

    def _tick(self):
        self._remaining -= 1
        if self._remaining > 0:
            self.label.setText(str(self._remaining))
        elif self._remaining == 0:
            self.label.setText("SMILE!")
            self.label.setStyleSheet("color: #4ecca3;")
        else:
            self.timer.stop()
            self.on_shoot()
