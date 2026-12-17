"""Unit tests for Windows cursor tracking without moving the real cursor."""

import unittest
from unittest.mock import patch

from core.mouse_tracker import MouseTracker


class MouseTrackerTests(unittest.TestCase):
    @patch("core.mouse_tracker.time.time", side_effect=[100.0, 101.5])
    @patch(
        "core.mouse_tracker.win32api.GetCursorPos",
        side_effect=[(10, 20), (14, 27)],
    )
    def test_initial_and_updated_state_include_position_and_deltas(
        self, get_cursor_pos, clock
    ):
        tracker = MouseTracker()

        initial = tracker.get_state()
        self.assertEqual((initial.x, initial.y), (10, 20))
        self.assertEqual((initial.delta_x, initial.delta_y), (0, 0))
        self.assertFalse(initial.moving)
        self.assertEqual(initial.timestamp, 100.0)

        updated = tracker.update()
        self.assertEqual((updated.x, updated.y), (14, 27))
        self.assertEqual((updated.last_x, updated.last_y), (10, 20))
        self.assertEqual((updated.delta_x, updated.delta_y), (4, 7))
        self.assertTrue(updated.moving)
        self.assertEqual(updated.timestamp, 101.5)
        self.assertIs(tracker.get_state(), updated)
        self.assertEqual(get_cursor_pos.call_count, 2)
        self.assertEqual(clock.call_count, 2)

    @patch("core.mouse_tracker.time.time", side_effect=[200.0, 201.0, 202.0])
    @patch(
        "core.mouse_tracker.win32api.GetCursorPos",
        side_effect=[(8, 12), (11, 16), (11, 16)],
    )
    def test_stationary_update_clears_deltas_after_movement(
        self, get_cursor_pos, clock
    ):
        tracker = MouseTracker()
        tracker.update()

        stationary = tracker.update()

        self.assertEqual((stationary.x, stationary.y), (11, 16))
        self.assertEqual((stationary.last_x, stationary.last_y), (11, 16))
        self.assertEqual((stationary.delta_x, stationary.delta_y), (0, 0))
        self.assertFalse(stationary.moving)
        self.assertEqual(stationary.timestamp, 202.0)
        self.assertEqual(get_cursor_pos.call_count, 3)
        self.assertEqual(clock.call_count, 3)


if __name__ == "__main__":
    unittest.main()
