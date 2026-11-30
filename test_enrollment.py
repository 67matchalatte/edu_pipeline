"""Тесты класса Enrollment: переходы статуса, журнал, инкапсуляция."""

import unittest

from enrollment import Enrollment


class TestEnrollment(unittest.TestCase):
    """Модульные тесты enrollment.py."""

    def setUp(self):
        self.e = Enrollment("EDU-202609-0001", "ivanov@example.com", "PY-100")

    def test_default_status_is_new(self):
        self.assertEqual(self.e.status, "new")

    def test_unknown_initial_status_raises(self):
        with self.assertRaises(ValueError):
            Enrollment("EDU-202609-0002", "a@b.ru", "PY-100", status="paused")

    def test_full_valid_chain(self):
        for status in ("on_review", "enrolled", "completed"):
            self.e.status = status
        self.assertEqual(self.e.status, "completed")

    def test_forbidden_transition_raises_and_keeps_status(self):
        with self.assertRaises(ValueError):
            self.e.status = "completed"
        self.assertEqual(self.e.status, "new")

    def test_same_status_is_forbidden(self):
        with self.assertRaises(ValueError):
            self.e.status = "new"

    def test_unknown_status_raises(self):
        with self.assertRaises(ValueError):
            self.e.status = "paused"

    def test_final_statuses_cannot_change(self):
        self.e.status = "cancelled"
        for status in ("new", "on_review", "enrolled", "completed"):
            with self.subTest(status=status):
                with self.assertRaises(ValueError):
                    self.e.status = status

    def test_history_records_old_new_and_time(self):
        self.e.status = "on_review"
        entry = self.e.history()[0]
        self.assertEqual((entry["old"], entry["new"]), ("new", "on_review"))
        self.assertIn("at", entry)

    def test_failed_attempt_is_not_logged(self):
        with self.assertRaises(ValueError):
            self.e.status = "completed"
        self.assertEqual(self.e.history(), [])

    def test_history_returns_copy(self):
        self.e.status = "on_review"
        copy = self.e.history()
        copy[0]["new"] = "HACKED"
        copy.clear()
        self.assertEqual(len(self.e.history()), 1)
        self.assertEqual(self.e.history()[0]["new"], "on_review")

    def test_enrollment_id_is_read_only(self):
        with self.assertRaises(AttributeError):
            self.e.enrollment_id = "EDU-999999-9999"


if __name__ == "__main__":
    unittest.main()
