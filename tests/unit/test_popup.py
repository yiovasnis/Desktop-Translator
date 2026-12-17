import os
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication

from gui.popup import TranslationPopup


class TranslationPopupTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.application = QApplication.instance() or QApplication([])

    def setUp(self):
        self.popup = TranslationPopup()

    def tearDown(self):
        self.popup.hide()
        self.application.processEvents()
        self.popup.deleteLater()
        self.application.processEvents()

    def test_shows_source_and_possible_translations_without_accepting_focus(self):
        self.popup.show_translation("book", ["libro", "reservar"], 100, 100)
        self.application.processEvents()

        self.assertTrue(self.popup.isVisible())
        self.assertEqual(self.popup.source_label.text(), "book")
        self.assertEqual(self.popup.translation_label.text(), "libro\nreservar")
        flags = self.popup.windowFlags()
        self.assertTrue(flags & Qt.WindowType.WindowDoesNotAcceptFocus)
        self.assertTrue(flags & Qt.WindowType.WindowTransparentForInput)
        self.assertTrue(self.popup.testAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating))

    def test_single_translation_string_is_not_split_into_characters(self):
        self.popup.show_translation("word", "palabra", 100, 100)
        self.assertEqual(self.popup.translation_label.text(), "palabra")

    def test_displays_unknown_and_error_states(self):
        self.popup.show_translation("quizzicalword", [], 100, 100)
        self.assertEqual(self.popup.translation_label.text(), "No translation found")

        self.popup.show_translation("hello", [], 100, 100, error="offline")
        self.assertEqual(self.popup.translation_label.text(), "Translation unavailable")

    def test_empty_source_hides_popup(self):
        self.popup.show_translation("word", ["palabra"], 100, 100)
        self.popup.show_translation("", ["palabra"], 100, 100)
        self.assertFalse(self.popup.isVisible())

    def test_popup_position_stays_inside_available_screen_area(self):
        screen = self.application.primaryScreen()
        bounds = screen.availableGeometry()
        self.popup.show_translation(
            "word", ["palabra"], bounds.right() + 100, bounds.bottom() + 100
        )
        self.application.processEvents()

        geometry = self.popup.frameGeometry()
        self.assertLessEqual(geometry.right(), bounds.right())
        self.assertLessEqual(geometry.bottom(), bounds.bottom())
        self.assertGreaterEqual(geometry.left(), bounds.left())
        self.assertGreaterEqual(geometry.top(), bounds.top())


if __name__ == "__main__":
    unittest.main()
