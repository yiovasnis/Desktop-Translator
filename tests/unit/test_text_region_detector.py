import unittest

import numpy as np

from core.screen_capture import ScreenCapture
from core.screen_frame import ScreenFrame
from core.text_region_detector import TextRegionDetector


class FakeCaptureClient:
    monitors = [
        {"left": -4, "top": -2, "width": 8, "height": 6},
        {"left": 0, "top": 0, "width": 4, "height": 4},
    ]

    def __init__(self):
        self.grabbed_monitor = None
        self.closed = False

    def grab(self, monitor):
        self.grabbed_monitor = monitor
        return np.arange(8 * 6 * 4, dtype=np.uint8).reshape((6, 8, 4))

    def close(self):
        self.closed = True


class ScreenCaptureTests(unittest.TestCase):
    def test_capture_frame_preserves_virtual_desktop_coordinates(self):
        client = FakeCaptureClient()
        capture = ScreenCapture(client)

        frame = capture.capture_frame()

        self.assertEqual((frame.x, frame.y, frame.width, frame.height), (-4, -2, 8, 6))
        self.assertEqual(frame.image.shape, (6, 8, 3))
        self.assertEqual(frame.image[0, 0].tolist(), [0, 1, 2])
        self.assertIs(client.grabbed_monitor, client.monitors[0])

    def test_capture_keeps_legacy_image_return_value(self):
        capture = ScreenCapture(FakeCaptureClient())

        image = capture.capture()

        self.assertIsInstance(image, np.ndarray)
        self.assertEqual(image.shape, (6, 8, 3))

    def test_close_releases_capture_client(self):
        client = FakeCaptureClient()
        ScreenCapture(client).close()
        self.assertTrue(client.closed)


class TextRegionDetectorTests(unittest.TestCase):
    def setUp(self):
        self.image = np.zeros((10, 12, 3), dtype=np.uint8)
        self.frame = ScreenFrame(self.image, x=-5, y=10, width=12, height=10, timestamp=42)

    def test_returns_region_centered_on_cursor_with_absolute_coordinates(self):
        detector = TextRegionDetector(width=4, height=4)

        region = detector.detect(self.frame, cursor_x=-1, cursor_y=14)

        self.assertIsNotNone(region)
        self.assertEqual((region.x, region.y), (-3, 12))
        self.assertEqual((region.width, region.height), (4, 4))
        self.assertEqual(region.timestamp, 42)
        self.assertEqual(region.image.shape, (4, 4, 3))

    def test_region_is_clamped_at_screen_edges(self):
        detector = TextRegionDetector(width=6, height=6)

        region = detector.detect(self.frame, cursor_x=-5, cursor_y=10)

        self.assertEqual((region.x, region.y), (-5, 10))
        self.assertEqual((region.width, region.height), (6, 6))

    def test_no_region_is_returned_when_cursor_is_outside_frame(self):
        detector = TextRegionDetector(width=4, height=4)

        self.assertIsNone(detector.detect(self.frame, cursor_x=7, cursor_y=10))
        self.assertIsNone(detector.detect(self.frame, cursor_x=-5, cursor_y=20))

    def test_region_cannot_have_non_positive_dimensions(self):
        with self.assertRaises(ValueError):
            TextRegionDetector(width=0, height=4)


class ScreenFrameTests(unittest.TestCase):
    def test_frame_rejects_dimensions_that_do_not_match_the_image(self):
        with self.assertRaises(ValueError):
            ScreenFrame(np.zeros((2, 3, 3), dtype=np.uint8), 0, 0, 4, 2)
