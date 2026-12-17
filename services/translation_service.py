"""Provider-independent translation service for English-to-Spanish words."""

from collections import OrderedDict
from collections.abc import Iterable
from dataclasses import dataclass
import logging

from services.translation_provider import TranslationProvider


logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class TranslationResult:
    source_text: str
    translations: tuple[str, ...] = ()
    error: str | None = None

    @property
    def found(self) -> bool:
        return bool(self.translations)


class TranslationService:
    """Translate English text while allowing the provider to be replaced."""

    cache_capacity = 256

    def __init__(self, provider: TranslationProvider | None = None) -> None:
        if provider is None:
            from services.providers.mymemory import MyMemoryProvider

            provider = MyMemoryProvider()
        self._provider = provider
        self._cache: OrderedDict[str, TranslationResult] = OrderedDict()

    def translate(self, text: str) -> TranslationResult:
        if not isinstance(text, str):
            return TranslationResult(source_text="", error="Translation input must be text.")
        source_text = text.strip()
        if not source_text:
            return TranslationResult(source_text="")

        cache_key = source_text.casefold()
        if cache_key in self._cache:
            self._cache.move_to_end(cache_key)
            return self._cache[cache_key]

        try:
            candidates = self._provider.translate(source_text)
            if isinstance(candidates, str):
                candidates = [candidates]
            translations = self._normalize(candidates)
        except Exception as error:
            logger.exception("Translation provider failed")
            return TranslationResult(source_text=source_text, error=str(error))

        result = TranslationResult(source_text, translations)
        self._cache[cache_key] = result
        if len(self._cache) > self.cache_capacity:
            self._cache.popitem(last=False)
        return result

    @staticmethod
    def _normalize(candidates: Iterable[str]) -> tuple[str, ...]:
        translations = []
        seen = set()
        for candidate in candidates:
            if not isinstance(candidate, str):
                continue
            value = candidate.strip()
            if not value:
                continue
            key = value.casefold()
            if key not in seen:
                seen.add(key)
                translations.append(value)
        return tuple(translations)
