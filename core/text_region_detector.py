"""Select a screen crop around the cursor for downstream OCR."""

from typing import Optional

from core.screen_frame import ScreenFrame


class TextRegionDetector:
    """Return a bounded image region centered on an on-screen cursor.

    This component locates the screen area to inspect. OCR determines whether
    the area contains readable text.
    """

    def __init__(self, width: int = 640, height: int = 240) -> None:
        if width <= 0 or height <= 0:
            raise ValueError("Region dimensions must be positive.")
        self.width = width
        self.height = height

    def detect(
        self, frame: ScreenFrame, cursor_x: int, cursor_y: int
    ) -> Optional[ScreenFrame]:
        """Return a crop around the cursor, or ``None`` outside the frame."""
        if not (
            frame.x <= cursor_x < frame.x + frame.width
            and frame.y <= cursor_y < frame.y + frame.height
        ):
            return None

        crop_width = min(self.width, frame.width)
        crop_height = min(self.height, frame.height)
        left = self._bounded_start(
            cursor_x - crop_width // 2, frame.x, frame.x + frame.width - crop_width
        )
        top = self._bounded_start(
            cursor_y - crop_height // 2, frame.y, frame.y + frame.height - crop_height
        )
        x_offset = left - frame.x
        y_offset = top - frame.y
        image = frame.image[
            y_offset : y_offset + crop_height,
            x_offset : x_offset + crop_width,
        ].copy()
        if image.size == 0:
            return None
        return ScreenFrame(
            image=image,
            x=left,
            y=top,
            width=crop_width,
            height=crop_height,
            timestamp=frame.timestamp,
        )

    @staticmethod
    def _bounded_start(value: int, minimum: int, maximum: int) -> int:
        return max(minimum, min(value, maximum))
