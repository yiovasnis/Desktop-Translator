"""A small, non-activating popup for translation results."""

from collections.abc import Sequence

from PySide6.QtCore import QPoint, Qt
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget


class TranslationPopup(QWidget):
    """Show a translation near the cursor without taking focus or input."""

    def __init__(self, parent=None) -> None:
        flags = (
            Qt.WindowType.Tool
            | Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.WindowDoesNotAcceptFocus
            | Qt.WindowType.WindowTransparentForInput
        )
        super().__init__(parent, flags)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, True)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.setObjectName("translationPopup")
        self.setStyleSheet(
            "QWidget#translationPopup {"
            " background: #20242b; color: #f5f7fa;"
            " border: 1px solid #4a515d; border-radius: 8px;"
            "} QLabel { border: none; background: transparent; }"
        )

        self.source_label = QLabel(self)
        self.source_label.setObjectName("sourceText")
        self.source_label.setWordWrap(True)
        self.source_label.setStyleSheet("font-weight: 600; color: #dce4ee;")

        self.translation_label = QLabel(self)
        self.translation_label.setObjectName("translationText")
        self.translation_label.setWordWrap(True)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 9, 12, 9)
        layout.setSpacing(4)
        layout.addWidget(self.source_label)
        layout.addWidget(self.translation_label)
        self.setMaximumWidth(360)
        self.hide()

    def show_translation(
        self,
        source_text: str,
        translations: Sequence[str] | str | None,
        cursor_x: int,
        cursor_y: int,
        error: str | None = None,
    ) -> None:
        """Render a result near the cursor, or hide for an empty source."""
        source_text = source_text.strip() if isinstance(source_text, str) else ""
        if not source_text:
            self.hide()
            return

        if isinstance(translations, str):
            translations = [translations]
        candidates = [
            translation.strip()
            for translation in (translations or ())
            if isinstance(translation, str) and translation.strip()
        ]
        self.source_label.setText(source_text)
        if candidates:
            self.translation_label.setText("\n".join(candidates[:3]))
        elif error:
            self.translation_label.setText("Translation unavailable")
        else:
            self.translation_label.setText("No translation found")

        self.adjustSize()
        self._move_near_cursor(int(cursor_x), int(cursor_y))
        self.show()

    def show_result(self, result, cursor_x: int, cursor_y: int) -> None:
        """Display a provider-independent result object from the service layer."""
        self.show_translation(
            getattr(result, "source_text", ""),
            getattr(result, "translations", ()),
            cursor_x,
            cursor_y,
            error=getattr(result, "error", None),
        )

    def _move_near_cursor(self, cursor_x: int, cursor_y: int) -> None:
        cursor = QPoint(cursor_x, cursor_y)
        screen = QGuiApplication.screenAt(cursor) or QGuiApplication.primaryScreen()
        if screen is None:
            self.move(cursor_x + 16, cursor_y + 20)
            return

        bounds = screen.availableGeometry()
        x = cursor_x + 16
        y = cursor_y + 20
        if x + self.width() > bounds.right() + 1:
            x = cursor_x - self.width() - 16
        if y + self.height() > bounds.bottom() + 1:
            y = cursor_y - self.height() - 20
        x = max(bounds.left(), min(x, bounds.right() - self.width() + 1))
        y = max(bounds.top(), min(y, bounds.bottom() - self.height() + 1))
        self.move(x, y)
