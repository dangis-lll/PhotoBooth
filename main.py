#!/usr/bin/env python3
"""
Photo Booth MVP — Windows-native photo booth application.
Uses Sony CrSDK via local HTTP wrapper for camera control.
"""
import sys
import logging
from pathlib import Path

# Ensure project root is on path
sys.path.insert(0, str(Path(__file__).parent))

from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QIcon

from ui.main_window import MainWindow

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
log = logging.getLogger("photobooth")


def main():
    log.info("Starting Photo Booth...")

    app = QApplication(sys.argv)
    app.setApplicationName("PhotoBooth")

    # Set app icon if available
    icon_path = Path(__file__).parent / "assets" / "icon.png"
    if icon_path.exists():
        app.setWindowIcon(QIcon(str(icon_path)))

    # Dark palette fallback
    app.setStyle("Fusion")

    window = MainWindow()
    window.show()

    log.info("Photo Booth ready.")
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
