import os
import unittest
from types import SimpleNamespace

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication

from gui.popup_controller import PopupDismissController


class FakePopup:
    def __init__(self):
        self.visible = False
        self.last_result = None
        self.last_position = None

    def show_result(self, result, cursor_x, cursor_y):
        self.visible = True
        self.last_result = result
        self.last_position = (cursor_x, cursor_y)

    def hide(self):
        self.visible = False


class PopupDismissControllerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.application = QApplication.instance() or QApplication([])

    def setUp(self):
        self.position = [12, 24]
        self.popup = FakePopup()
        self.controller = PopupDismissController(
            self.popup, cursor_position=lambda: tuple(self.position), interval_ms=80
        )
        self.word = SimpleNamespace(x=10, y=20, width=8, height=10)
        self.result = SimpleNamespace(source_text="word", translations=("palabra",), error=None)

    def tearDown(self):
        self.controller.dismiss()
        self.controller.deleteLater()
        self.application.processEvents()

    def test_popup_stays_visible_while_cursor_remains_on_the_word(self):
        self.controller.show_for_word(self.result, self.word)

        self.assertTrue(self.popup.visible)
        self.assertTrue(self.controller.is_monitoring)
        self.assertEqual(self.popup.last_position, (14, 25))
        self.assertFalse(self.controller.check_cursor())
        self.assertTrue(self.popup.visible)

    def test_popup_hides_when_cursor_leaves_word_bounds(self):
        self.controller.show_for_word(self.result, self.word)
        self.position[:] = [18, 24]

        dismissed = self.controller.check_cursor()

        self.assertTrue(dismissed)
        self.assertFalse(self.popup.visible)
        self.assertFalse(self.controller.is_monitoring)

    def test_new_word_can_be_shown_after_previous_popup_is_dismissed(self):
        self.controller.show_for_word(self.result, self.word)
        self.position[:] = [100, 100]
        self.assertTrue(self.controller.check_cursor())

        next_word = SimpleNamespace(x=90, y=90, width=20, height=12)
        next_result = SimpleNamespace(source_text="next", translations=("siguiente",), error=None)
        self.position[:] = [95, 95]
        self.controller.show_for_word(next_result, next_word)

        self.assertTrue(self.popup.visible)
        self.assertTrue(self.controller.is_monitoring)
        self.assertIs(self.popup.last_result, next_result)

    def test_invalid_word_bounds_do_not_start_monitoring(self):
        invalid_word = SimpleNamespace(x=0, y=0, width=0, height=10)

        self.controller.show_for_word(self.result, invalid_word)

        self.assertFalse(self.popup.visible)
        self.assertFalse(self.controller.is_monitoring)

    def test_polling_interval_must_be_positive(self):
        with self.assertRaises(ValueError):
            PopupDismissController(self.popup, interval_ms=0)


if __name__ == "__main__":
    unittest.main()
