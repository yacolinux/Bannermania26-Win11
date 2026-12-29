"""Application entry point for BannerMania-Linux (native Wayland / X11 Qt6)."""

from __future__ import annotations

import os
import sys

from PyQt6.QtWidgets import QApplication

from .ui.main_window import MainWindow


def main() -> int:
    if "QT_QPA_PLATFORM" not in os.environ and os.environ.get("WAYLAND_DISPLAY"):
        os.environ["QT_QPA_PLATFORM"] = "wayland;xcb"

    app = QApplication(sys.argv)
    app.setApplicationName("BannerMania-Linux")
    app.setDesktopFileName("bannermania-linux")

    win = MainWindow()
    win.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
