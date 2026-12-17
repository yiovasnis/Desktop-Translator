import json
import unittest
from urllib.parse import parse_qs, urlparse

from services.providers.mymemory import MyMemoryProvider
from services.translation_provider import TranslationProviderError
from services.translation_service import TranslationService


class FakeResponse:
    def __init__(self, payload, status=200):
        self.payload = payload
        self.status = status

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        return False

    def read(self):
        if isinstance(self.payload, bytes):
            return self.payload
        return json.dumps(self.payload).encode("utf-8")


class FakeProvider:
    def __init__(self, translations=None, error=None):
        self.translations = translations or []
        self.error = error
        self.calls = []

    def translate(self, text):
        self.calls.append(text)
        if self.error:
            raise self.error
        return self.translations


class MyMemoryProviderTests(unittest.TestCase):
    def test_uses_encoded_english_to_spanish_request_and_returns_alternatives(self):
        payload = {
            "responseStatus": 200,
            "responseData": {"translatedText": "Hola", "match": 0.95},
            "matches": [
                {"translation": "Hola", "match": 0.99},
                {"translation": "Buenas", "match": 0.8},
                {"translation": "ignored", "match": 0.2},
            ],
        }
        requests = []

        def opener(request, timeout):
            requests.append((request, timeout))
            return FakeResponse(payload)

        translations = MyMemoryProvider(opener=opener, timeout=3).translate("Hello world")

        self.assertEqual(translations, ["Hola", "Buenas"])
        request, timeout = requests[0]
        self.assertEqual(parse_qs(urlparse(request.full_url).query), {
            "q": ["Hello world"], "langpair": ["en|es"]
        })
        self.assertEqual(timeout, 3)

    def test_unknown_word_returns_no_translation(self):
        payload = {
            "responseStatus": 200,
            "responseData": {"translatedText": "gibberishxyz", "match": 0},
            "matches": [],
        }
        provider = MyMemoryProvider(opener=lambda request, timeout: FakeResponse(payload))
        self.assertEqual(provider.translate("gibberishxyz"), [])

    def test_provider_rejects_unsuccessful_api_responses(self):
        payload = {"responseStatus": 400, "responseDetails": "Unsupported language pair"}
        provider = MyMemoryProvider(opener=lambda request, timeout: FakeResponse(payload))

        with self.assertRaisesRegex(TranslationProviderError, "Unsupported language pair"):
            provider.translate("Hello")

    def test_provider_rejects_malformed_json(self):
        provider = MyMemoryProvider(opener=lambda request, timeout: FakeResponse(b"not json"))

        with self.assertRaisesRegex(TranslationProviderError, "invalid JSON"):
            provider.translate("Hello")

    def test_provider_rejects_overlong_input(self):
        provider = MyMemoryProvider(opener=lambda request, timeout: self.fail("request should not run"))

        with self.assertRaises(TranslationProviderError):
            provider.translate("x" * 501)


class TranslationServiceTests(unittest.TestCase):
    def test_provider_is_injectable_and_translations_are_normalized(self):
        provider = FakeProvider([" Hola ", "hola", "Buenas"])
        service = TranslationService(provider=provider)

        result = service.translate("  Hello  ")

        self.assertEqual(result.source_text, "Hello")
        self.assertEqual(result.translations, ("Hola", "Buenas"))
        self.assertTrue(result.found)
        self.assertIsNone(result.error)

    def test_successful_results_are_cached_case_insensitively(self):
        provider = FakeProvider(["Hola"])
        service = TranslationService(provider=provider)

        first = service.translate("Hello")
        second = service.translate(" hello ")

        self.assertEqual(first, second)
        self.assertEqual(provider.calls, ["Hello"])

    def test_memory_cache_is_bounded(self):
        provider = FakeProvider(["translation"])
        service = TranslationService(provider=provider)
        service.cache_capacity = 2

        service.translate("first")
        service.translate("second")
        service.translate("third")
        service.translate("first")

        self.assertEqual(provider.calls, ["first", "second", "third", "first"])

    def test_empty_or_invalid_input_does_not_call_provider(self):
        provider = FakeProvider(["Hola"])
        service = TranslationService(provider=provider)

        self.assertFalse(service.translate("   ").found)
        self.assertIn("must be text", service.translate(None).error)
        self.assertEqual(provider.calls, [])

    def test_unknown_word_is_returned_as_not_found(self):
        result = TranslationService(provider=FakeProvider([])).translate("qzxword")
        self.assertFalse(result.found)
        self.assertIsNone(result.error)

    def test_provider_failure_is_reported_without_escaping(self):
        service = TranslationService(provider=FakeProvider(error=RuntimeError("offline")))

        with self.assertLogs("services.translation_service", level="ERROR"):
            result = service.translate("Hello")

        self.assertFalse(result.found)
        self.assertEqual(result.error, "offline")


if __name__ == "__main__":
    unittest.main()
