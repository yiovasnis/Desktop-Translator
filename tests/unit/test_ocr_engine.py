import json
import unittest
from types import SimpleNamespace

import numpy as np

from core.ocr_engine import OCREngine


class FakeOCR:
    def __init__(self, results=None, error=None):
        self.results = results
        self.error = error
        self.image = None

    def predict(self, image):
        self.image = image
        if self.error:
            raise self.error
        return self.results


class JSONResult:
    def __init__(self, payload):
        self.json = payload


class OCREngineTests(unittest.TestCase):
    def setUp(self):
        self.frame = SimpleNamespace(image=object(), x=100, y=50)

    def test_recognizes_words_and_maps_boxes_to_absolute_screen_coordinates(self):
        payload = {
            "res": {
                "rec_texts": ["Hello world", "ignored", "123", "!!!"],
                "rec_scores": [0.9, 0.4, 0.99, 0.99],
                "rec_boxes": [
                    [10, 20, 110, 40],
                    [0, 0, 20, 10],
                    [0, 0, 30, 10],
                    [0, 0, 30, 10],
                ],
            }
        }
        engine = OCREngine(FakeOCR([JSONResult(payload)]))

        words = engine.process(self.frame)

        self.assertEqual([word.text for word in words], ["Hello", "world"])
        self.assertEqual((words[0].x, words[0].y), (110, 70))
        self.assertEqual((words[0].width, words[0].height), (45, 20))
        self.assertEqual((words[1].x, words[1].width), (165, 45))
        self.assertAlmostEqual(words[0].confidence, 0.9)

    def test_accepts_json_strings_and_callable_json_attributes(self):
        payload = {"rec_texts": ["can't"], "rec_scores": [0.8], "rec_boxes": [[1, 2, 51, 22]]}
        result = SimpleNamespace(json=lambda: json.dumps(payload))
        words = OCREngine(FakeOCR([result])).process(self.frame)
        self.assertEqual([word.text for word in words], ["can't"])

    def test_accepts_polygon_boxes(self):
        payload = {
            "rec_texts": ["Word"],
            "rec_scores": [0.8],
            "rec_boxes": [[[1, 2], [21, 2], [21, 12], [1, 12]]],
        }
        words = OCREngine(FakeOCR([payload])).process(self.frame)
        self.assertEqual((words[0].x, words[0].y), (101, 52))
        self.assertEqual((words[0].width, words[0].height), (20, 10))

    def test_accepts_numpy_integer_box_coordinates(self):
        payload = {
            "rec_texts": ["Word"],
            "rec_scores": [0.8],
            "rec_boxes": np.array([[1, 2, 21, 12]], dtype=np.int16),
        }
        words = OCREngine(FakeOCR([payload])).process(self.frame)
        self.assertEqual((words[0].x, words[0].y), (101, 52))
        self.assertEqual((words[0].width, words[0].height), (20, 10))

    def test_empty_or_missing_text_returns_no_words(self):
        self.assertEqual(OCREngine(FakeOCR([])).process(self.frame), [])
        self.assertEqual(OCREngine(FakeOCR([])).process(None), [])

    def test_prediction_failure_is_logged_and_does_not_escape(self):
        engine = OCREngine(FakeOCR(error=RuntimeError("model unavailable")))

        with self.assertLogs("core.ocr_engine", level="ERROR"):
            words = engine.process(self.frame)

        self.assertEqual(words, [])

    def test_confidence_threshold_is_validated(self):
        with self.assertRaises(ValueError):
            OCREngine(FakeOCR([]), confidence_threshold=1.1)


if __name__ == "__main__":
    unittest.main()
