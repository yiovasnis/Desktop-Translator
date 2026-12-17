"""English text recognition backed by PaddleOCR 3.x."""

import json
import logging
import math
import re
from collections.abc import Mapping

from core.word import Word


logger = logging.getLogger(__name__)
_WORD_PATTERN = re.compile(r"[A-Za-z]+(?:['’\-][A-Za-z]+)*")


class OCREngine:
    """Recognize English words and map their boxes to desktop coordinates."""

    def __init__(
        self, engine=None, lang: str = "en", confidence_threshold: float = 0.5
    ):
        if not 0.0 <= confidence_threshold <= 1.0:
            raise ValueError("The confidence threshold must be between 0 and 1.")
        self._engine = engine
        self.lang = lang
        self.confidence_threshold = confidence_threshold

    def process(self, frame) -> list[Word]:
        """Return recognized words, logging OCR failures instead of raising."""
        if frame is None:
            return []

        try:
            results = self._get_engine().predict(frame.image)
        except Exception:
            logger.exception("OCR prediction failed")
            return []

        if results is None:
            return []

        words = []
        for result in results:
            try:
                words.extend(self._parse_result(result, frame))
            except (KeyError, TypeError, ValueError, AttributeError, json.JSONDecodeError):
                logger.exception("Could not parse an OCR result")
        return words

    def _get_engine(self):
        if self._engine is None:
            from paddleocr import PaddleOCR

            self._engine = PaddleOCR(
                lang=self.lang,
                engine="paddle",
                use_doc_orientation_classify=False,
                use_doc_unwarping=False,
                use_textline_orientation=False,
            )
        return self._engine

    def _parse_result(self, result, frame) -> list[Word]:
        data = self._result_mapping(result)
        if isinstance(data.get("res"), Mapping):
            data = data["res"]

        texts = data.get("rec_texts", [])
        scores = data.get("rec_scores", [])
        boxes = data.get("rec_boxes", [])
        if isinstance(texts, (str, bytes)):
            return []

        words = []
        for index, text in enumerate(texts):
            if index >= len(scores) or index >= len(boxes):
                continue
            try:
                score = float(scores[index])
            except (TypeError, ValueError):
                continue
            if not math.isfinite(score) or score < self.confidence_threshold:
                continue
            if not isinstance(text, str) or not text.strip():
                continue

            bounds = self._box_bounds(boxes[index])
            if bounds is None:
                continue
            x1, y1, x2, y2 = bounds
            box_width = x2 - x1
            box_height = y2 - y1
            if box_width <= 0 or box_height <= 0:
                continue

            line_length = max(len(text), 1)
            for match in _WORD_PATTERN.finditer(text):
                left = x1 + box_width * match.start() / line_length
                right = x1 + box_width * match.end() / line_length
                word_x = int(round(left)) + int(frame.x)
                word_right = int(round(right)) + int(frame.x)
                words.append(
                    Word(
                        text=match.group(),
                        x=word_x,
                        y=int(round(y1)) + int(frame.y),
                        width=max(1, word_right - word_x),
                        height=max(1, int(round(box_height))),
                        confidence=score,
                    )
                )
        return words

    @staticmethod
    def _result_mapping(result) -> Mapping:
        if isinstance(result, Mapping):
            data = result
        else:
            data = getattr(result, "json", {})
            if callable(data):
                data = data()
            if isinstance(data, str):
                data = json.loads(data)
        if not isinstance(data, Mapping):
            return {}
        return data

    @staticmethod
    def _box_bounds(box):
        try:
            coordinates = list(box)
        except TypeError:
            return None

        if len(coordinates) == 4:
            try:
                x1, y1, x2, y2 = (float(value) for value in coordinates)
            except (TypeError, ValueError):
                pass
            else:
                return x1, y1, x2, y2

        try:
            points = [(float(point[0]), float(point[1])) for point in coordinates]
        except (TypeError, ValueError, IndexError):
            return None
        if not points:
            return None
        xs, ys = zip(*points)
        return min(xs), min(ys), max(xs), max(ys)
