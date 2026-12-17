import os
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication

from gui.tray import SystemTrayController


class FakeLifecycle:
    def __init__(self):
        self.is_running = True
        self.is_active = True
        self.calls = []

    def activate(self):
        self.calls.append("activate")
        self.is_active = True

    def deactivate(self):
        self.calls.append("deactivate")
        self.is_active = False

    def stop(self):
        self.calls.append("stop")
        self.is_active = False
        self.is_running = False


class SystemTrayControllerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.application = QApplication.instance() or QApplication([])

    def setUp(self):
        self.lifecycle = FakeLifecycle()
        self.quit_calls = []
        self.tray = SystemTrayController(
            self.lifecycle,
            quit_application=lambda: self.quit_calls.append("quit"),
            availability_check=lambda: True,
        )

    def tearDown(self):
        self.tray.tray_icon.hide()
        self.tray.menu.deleteLater()
        self.application.processEvents()

    def test_menu_exposes_status_activation_pause_and_exit(self):
        labels = [action.text() for action in self.tray.menu.actions() if not action.isSeparator()]

        self.assertEqual(
            labels,
            [
                "Translator: active",
                "Activate translator",
                "Deactivate translator",
                "Exit Desktop Translator",
            ],
        )
        self.assertFalse(self.tray.status_action.isEnabled())

    def test_activate_and_deactivate_update_lifecycle_and_tooltip(self):
        self.tray.deactivate()
        self.assertEqual(self.lifecycle.calls, ["deactivate"])
        self.assertEqual(self.tray.status_action.text(), "Translator: paused")
        self.assertTrue(self.tray.activate_action.isEnabled())
        self.assertFalse(self.tray.deactivate_action.isEnabled())

        self.tray.activate()
        self.assertEqual(self.lifecycle.calls, ["deactivate", "activate"])
        self.assertEqual(self.tray.status_action.text(), "Translator: active")
        self.assertIn("active", self.tray.tray_icon.toolTip())

    def test_double_click_toggles_activation(self):
        reason = self.tray.tray_icon.ActivationReason.DoubleClick
        self.tray._on_activated(reason)
        self.assertFalse(self.lifecycle.is_active)
        self.tray._on_activated(reason)
        self.assertTrue(self.lifecycle.is_active)

    def test_exit_stops_application_and_quits_event_loop(self):
        self.tray.exit()

        self.assertEqual(self.lifecycle.calls, ["stop"])
        self.assertFalse(self.lifecycle.is_running)
        self.assertEqual(self.quit_calls, ["quit"])

    def test_tray_icon_has_a_standard_system_icon(self):
        self.assertFalse(self.tray.tray_icon.icon().isNull())

    def test_show_checks_for_system_tray_availability(self):
        self.tray._availability_check = lambda: False
        self.assertFalse(self.tray.show())
        self.assertFalse(self.tray.tray_icon.isVisible())

        self.tray._availability_check = lambda: True
        self.assertTrue(self.tray.show())
        self.assertTrue(self.tray.tray_icon.isVisible())


if __name__ == "__main__":
    unittest.main()
