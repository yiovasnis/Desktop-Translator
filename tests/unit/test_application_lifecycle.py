import unittest

from core.application_lifecycle import ApplicationLifecycle


class ApplicationLifecycleTests(unittest.TestCase):
    def setUp(self):
        self.application = ApplicationLifecycle()

    def test_start_runs_application_with_translation_active(self):
        self.application.start()

        self.assertTrue(self.application.is_running)
        self.assertTrue(self.application.is_active)

    def test_translation_can_be_deactivated_and_reactivated_without_stopping(self):
        self.application.start()

        self.application.deactivate()
        self.assertTrue(self.application.is_running)
        self.assertFalse(self.application.is_active)

        self.application.activate()
        self.assertTrue(self.application.is_running)
        self.assertTrue(self.application.is_active)

    def test_stop_marks_application_stopped_and_unblocks_waiter(self):
        self.application.start()

        self.application.stop()

        self.assertFalse(self.application.is_running)
        self.assertFalse(self.application.is_active)
        self.assertTrue(self.application.wait_for_shutdown(timeout=0))

    def test_activation_before_start_is_rejected(self):
        with self.assertRaises(RuntimeError):
            self.application.activate()

    def test_start_and_stop_are_idempotent(self):
        self.application.start()
        self.application.start()
        self.application.stop()
        self.application.stop()

        self.assertFalse(self.application.is_running)
        self.assertFalse(self.application.is_active)


if __name__ == "__main__":
    unittest.main()
