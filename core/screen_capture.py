"""Capture the virtual desktop and preserve screen coordinate metadata."""

import numpy as np

from core.screen_frame import ScreenFrame


class ScreenCapture:
    def __init__(self, capture_client=None):
        if capture_client is None:
            import mss

            capture_client = mss.mss()
        self._capture_client = capture_client

    def capture_frame(self) -> ScreenFrame:
        """Capture the complete virtual desktop, including all monitors."""
        monitor = self._capture_client.monitors[0]
        screenshot = np.asarray(self._capture_client.grab(monitor))
        if screenshot.ndim != 3 or screenshot.shape[2] < 3:
            raise RuntimeError("Screen capture returned an invalid color image.")

        # MSS returns BGRA. Keep the BGR channels expected by OpenCV and OCR.
        image = screenshot[:, :, :3].copy()
        return ScreenFrame(
            image=image,
            x=int(monitor["left"]),
            y=int(monitor["top"]),
            width=int(monitor["width"]),
            height=int(monitor["height"]),
        )

    def capture(self) -> np.ndarray:
        """Return a BGR image for callers using the original capture API."""
        return self.capture_frame().image

    def close(self) -> None:
        close = getattr(self._capture_client, "close", None)
        if close is not None:
            close()
