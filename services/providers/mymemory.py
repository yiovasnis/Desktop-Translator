"""MyMemory REST translation provider."""

import html
import json
import math
from collections.abc import Mapping
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from services.translation_provider import TranslationProviderError


class MyMemoryProvider:
    """Translate English text into Spanish through the public MyMemory API."""

    endpoint = "https://api.mymemory.translated.net/get"

    def __init__(self, opener=None, timeout: float = 5.0) -> None:
        if timeout <= 0:
            raise ValueError("The request timeout must be positive.")
        self._opener = opener or urlopen
        self.timeout = timeout

    def translate(self, text: str) -> list[str]:
        if not text or len(text.encode("utf-8")) > 500:
            raise TranslationProviderError(
                "Translation input must contain 1 to 500 UTF-8 bytes."
            )

        query = urlencode({"q": text, "langpair": "en|es"})
        request = Request(
            f"{self.endpoint}?{query}",
            headers={"User-Agent": "Desktop-Translator/1.0"},
            method="GET",
        )
        try:
            with self._opener(request, timeout=self.timeout) as response:
                status = getattr(response, "status", 200)
                body = response.read()
        except (OSError, URLError, TimeoutError) as error:
            raise TranslationProviderError(
                "The translation service could not be reached."
            ) from error

        if status < 200 or status >= 300:
            raise TranslationProviderError(f"The translation service returned HTTP {status}.")
        try:
            payload = json.loads(body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as error:
            raise TranslationProviderError(
                "The translation service returned invalid JSON."
            ) from error
        if not isinstance(payload, Mapping):
            raise TranslationProviderError("The translation service returned an invalid response.")

        response_status = payload.get("responseStatus")
        if response_status != 200:
            details = payload.get("responseDetails") or "The translation request failed."
            raise TranslationProviderError(str(details))

        candidates = []
        matches = payload.get("matches", [])
        if isinstance(matches, list):
            ranked = []
            for match in matches:
                if not isinstance(match, Mapping):
                    continue
                try:
                    score = float(match.get("match", 0))
                except (TypeError, ValueError):
                    continue
                if not math.isfinite(score) or score < 0.5:
                    continue
                translation = self._clean_translation(match.get("translation"))
                if translation:
                    ranked.append((score, translation))
            candidates.extend(value for _, value in sorted(ranked, reverse=True))

        response_data = payload.get("responseData")
        if isinstance(response_data, Mapping):
            translation = self._clean_translation(response_data.get("translatedText"))
            try:
                match_score = float(response_data.get("match", 0))
            except (TypeError, ValueError):
                match_score = 0.0
            if translation and (
                translation.casefold() != text.casefold()
                or (math.isfinite(match_score) and match_score >= 0.5)
            ):
                candidates.insert(0, translation)

        unique = []
        seen = set()
        for candidate in candidates:
            key = candidate.casefold()
            if key not in seen:
                seen.add(key)
                unique.append(candidate)
            if len(unique) == 3:
                break
        return unique

    @staticmethod
    def _clean_translation(value) -> str:
        if not isinstance(value, str):
            return ""
        return html.unescape(value).strip()
