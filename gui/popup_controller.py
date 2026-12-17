"""Hide a translation popup after the cursor leaves its recognized word."""

from collections.abc import Callable

from PySide6.QtCore import QObject, QTimer
from PySide6.QtGui import QCursor


class PopupDismissController(QObject):
    """Monitor one word's bounds and dismiss its popup when the cursor leaves."""

    def __init__(
        self,
        popup,
        cursor_position: Callable[[], tuple[int, int]] | None = None,
        interval_ms: int = 80,
        parent=None,
    ) -> None:
        super().__init__(parent)
        if interval_ms <= 0:
            raise ValueError("The cursor polling interval must be positive.")
        self._popup = popup
        self._cursor_position = cursor_position or self._read_cursor_position
        self._word_bounds: tuple[int, int, int, int] | None = None
        self._timer = QTimer(self)
        self._timer.setInterval(interval_ms)
        self._timer.timeout.connect(self.check_cursor)

    @property
    def is_monitoring(self) -> bool:
        return self._timer.isActive()

    def show_for_word(self, result, word) -> None:
        """Show a result and start tracking the corresponding word rectangle."""
        try:
            x = int(word.x)
            y = int(word.y)
            width = int(word.width)
            height = int(word.height)
        except (AttributeError, TypeError, ValueError):
            self.dismiss()
            return
        if width <= 0 or height <= 0 or not getattr(result, "source_text", ""):
            self.dismiss()
            return

        self._word_bounds = (x, y, width, height)
        self._popup.show_result(result, x + width // 2, y + height // 2)
        self._timer.start()

    def check_cursor(self) -> bool:
        """Return true when the current popup was dismissed."""
        if self._word_bounds is None:
            return False
        cursor_x, cursor_y = self._cursor_position()
        x, y, width, height = self._word_bounds
        inside = x <= cursor_x < x + width and y <= cursor_y < y + height
        if inside:
            return False
        self.dismiss()
        return True

    def dismiss(self) -> None:
        """Hide the popup without changing application or translator state."""
        self._timer.stop()
        self._word_bounds = None
        self._popup.hide()

    @staticmethod
    def _read_cursor_position() -> tuple[int, int]:
        position = QCursor.pos()
        return position.x(), position.y()
