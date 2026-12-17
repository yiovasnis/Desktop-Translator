"""Interfaces and errors shared by translation providers."""

from collections.abc import Sequence
from typing import Protocol


class TranslationProviderError(RuntimeError):
    """Raised when a translation provider returns an unusable response."""


class TranslationProvider(Protocol):
    def translate(self, text: str) -> Sequence[str]:
        """Return candidate translations for the supplied English text."""
