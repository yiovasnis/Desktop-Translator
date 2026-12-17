"""System tray controls for Desktop Translator."""

from collections.abc import Callable

from PySide6.QtGui import QAction
from PySide6.QtWidgets import QApplication, QMenu, QStyle, QSystemTrayIcon


class SystemTrayController:
    """Expose application activation and shutdown from a tray icon."""

    def __init__(
        self,
        lifecycle,
        quit_application: Callable[[], None],
        availability_check: Callable[[], bool] | None = None,
        parent=None,
    ) -> None:
        self._lifecycle = lifecycle
        self._quit_application = quit_application
        self._availability_check = (
            availability_check or QSystemTrayIcon.isSystemTrayAvailable
        )

        icon = QApplication.style().standardIcon(QStyle.StandardPixmap.SP_ComputerIcon)
        self.tray_icon = QSystemTrayIcon(icon, parent)
        self.menu = QMenu(parent)
        self.status_action = QAction("Translator: active", self.menu)
        self.status_action.setEnabled(False)
        self.activate_action = QAction("Activate translator", self.menu)
        self.deactivate_action = QAction("Deactivate translator", self.menu)
        self.exit_action = QAction("Exit Desktop Translator", self.menu)

        self.menu.addAction(self.status_action)
        self.menu.addSeparator()
        self.menu.addAction(self.activate_action)
        self.menu.addAction(self.deactivate_action)
        self.menu.addSeparator()
        self.menu.addAction(self.exit_action)
        self.tray_icon.setContextMenu(self.menu)
        self.tray_icon.activated.connect(self._on_activated)
        self.activate_action.triggered.connect(lambda: self.activate())
        self.deactivate_action.triggered.connect(lambda: self.deactivate())
        self.exit_action.triggered.connect(lambda: self.exit())
        self._refresh_state()

    def show(self) -> bool:
        """Show the tray entry if a desktop notification area is available."""
        if not self._availability_check():
            return False
        self._refresh_state()
        self.tray_icon.show()
        return True

    def activate(self) -> None:
        if self._lifecycle.is_running:
            self._lifecycle.activate()
        self._refresh_state()

    def deactivate(self) -> None:
        if self._lifecycle.is_running:
            self._lifecycle.deactivate()
        self._refresh_state()

    def exit(self) -> None:
        self._lifecycle.stop()
        self._refresh_state()
        self.tray_icon.hide()
        self._quit_application()

    def _refresh_state(self) -> None:
        running = bool(self._lifecycle.is_running)
        active = running and bool(self._lifecycle.is_active)
        self.status_action.setText(
            "Translator: active" if active else "Translator: paused"
        )
        self.activate_action.setEnabled(running and not active)
        self.deactivate_action.setEnabled(active)
        self.exit_action.setEnabled(running)
        state = "active" if active else "paused"
        self.tray_icon.setToolTip(f"Desktop Translator - {state}")

    def _on_activated(self, reason) -> None:
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            if self._lifecycle.is_active:
                self.deactivate()
            else:
                self.activate()
