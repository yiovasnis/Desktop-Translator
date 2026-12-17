"""A captured screen image and its desktop coordinates."""

from dataclasses import dataclass, field
import time

import numpy as np


@dataclass(frozen=True)
class ScreenFrame:
    image: np.ndarray
    x: int
    y: int
    width: int
    height: int
    timestamp: float = field(default_factory=time.time)

    def __post_init__(self) -> None:
        if self.image.ndim < 2:
            raise ValueError("Screen images must have at least two dimensions.")
        image_height, image_width = self.image.shape[:2]
        if (self.width, self.height) != (image_width, image_height):
            raise ValueError("Frame dimensions must match the image dimensions.")
        if self.width <= 0 or self.height <= 0:
            raise ValueError("Frame dimensions must be positive.")
