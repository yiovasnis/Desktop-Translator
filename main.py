"""Desktop Translator application entry point."""

import sys

from PySide6.QtWidgets import QApplication, QMessageBox

from core.application_lifecycle import ApplicationLifecycle
from gui.tray import SystemTrayController


def main() -> int:
    """Run the lifecycle and tray controls in the Qt event loop."""
    application = QApplication(sys.argv)
    application.setApplicationName("Desktop Translator")
    application.setQuitOnLastWindowClosed(False)

    lifecycle = ApplicationLifecycle()
    lifecycle.start()
    tray = SystemTrayController(
        lifecycle=lifecycle,
        quit_application=application.quit,
    )
    if not tray.show():
        lifecycle.stop()
        QMessageBox.critical(
            None,
            "Desktop Translator",
            "The system tray is unavailable. The application cannot run in the background.",
        )
        return 1

    application.aboutToQuit.connect(lifecycle.stop)
    return application.exec()


if __name__ == "__main__":
    raise SystemExit(main())
