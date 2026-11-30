"""Тесты валидаторов заявок (Этапы 3 и 7): нормальные, граничные и ошибочные случаи."""

import copy
import unittest

import validators


class TestValidators(unittest.TestCase):
    """Модульные тесты validators.py."""

    def setUp(self):
        # общий корректный набор данных, перед каждым тестом создаётся заново
        self.valid_courses = {"PY-100", "DA-200"}
        self.valid_row = {
            "enrollment_id": "EDU-202609-0001",
            "student_email": "ivanov@example.com",
            "course_code": "PY-100",
            "status": "enrolled",
            "created_date": "2026-09-14",
            "duration_hours": "36",
            "format": "online",
        }

    # --- enrollment_id ---

    def test_enrollment_id_valid(self):
        self.assertTrue(validators.validate_enrollment_id("EDU-202609-0001"))

    def test_enrollment_id_lowercase(self):
        self.assertFalse(validators.validate_enrollment_id("edu-202610-0015"))

    def test_enrollment_id_month_boundaries(self):
        # месяцы 01 и 12 существуют, 00 и 13 - нет
        self.assertTrue(validators.validate_enrollment_id("EDU-202601-0001"))
        self.assertTrue(validators.validate_enrollment_id("EDU-202612-0001"))
        self.assertFalse(validators.validate_enrollment_id("EDU-202600-0001"))
        self.assertFalse(validators.validate_enrollment_id("EDU-202613-0001"))

    def test_enrollment_id_digit_count(self):
        # в номере ровно 4 цифры: 3 и 5 цифр - за границей
        self.assertFalse(validators.validate_enrollment_id("EDU-202609-004"))
        self.assertFalse(validators.validate_enrollment_id("EDU-202609-00016"))

    def test_enrollment_id_none(self):
        self.assertFalse(validators.validate_enrollment_id(None))

    # --- student_email ---

    def test_email_valid(self):
        self.assertTrue(validators.validate_email("ivanov@example.com"))

    def test_email_double_at(self):
        self.assertFalse(validators.validate_email("user5@@example.ru"))

    def test_email_without_zone(self):
        self.assertFalse(validators.validate_email("smirnova@example"))

    def test_email_empty(self):
        self.assertFalse(validators.validate_email(""))

    # --- course_code ---

    def test_course_known_and_unknown(self):
        self.assertTrue(validators.validate_course("PY-100", self.valid_courses))
        self.assertFalse(validators.validate_course("XX-999", self.valid_courses))

    # --- status ---

    def test_status_all_valid(self):
        for status in ("new", "enrolled", "on_review", "completed", "cancelled"):
            self.assertTrue(validators.validate_status(status))

    def test_status_paused_is_not_allowed(self):
        # допущение: статуса paused в списке допустимых нет
        self.assertFalse(validators.validate_status("paused"))

    # --- created_date ---

    def test_date_valid_and_bad_format(self):
        self.assertTrue(validators.validate_date("2026-09-14"))
        self.assertFalse(validators.validate_date("2026/09/14"))

    # --- duration_hours ---

    def test_duration_boundaries(self):
        # ноль - граница, не валиден; чуть больше нуля - валиден
        self.assertFalse(validators.validate_duration("0"))
        self.assertTrue(validators.validate_duration("0.5"))

    def test_duration_negative_and_not_number(self):
        self.assertFalse(validators.validate_duration("-5"))
        self.assertFalse(validators.validate_duration("abc"))

    def test_duration_inf_and_nan(self):
        self.assertFalse(validators.validate_duration("inf"))
        self.assertFalse(validators.validate_duration("nan"))

    # --- format ---

    def test_format_valid_and_unknown(self):
        self.assertTrue(validators.validate_format("offline"))
        self.assertFalse(validators.validate_format("hybrid"))

    # --- строка целиком ---

    def test_row_valid_no_errors(self):
        self.assertEqual(validators.validate_row(self.valid_row, self.valid_courses), [])

    def test_row_collects_all_errors(self):
        # собираются ВСЕ ошибки строки, а не первая
        self.valid_row["enrollment_id"] = "EDU-2026AA-0016"
        self.valid_row["status"] = "paused"
        self.assertEqual(
            validators.validate_row(self.valid_row, self.valid_courses),
            ["неверный номер заявки", "неверный статус"],
        )

    def test_row_missing_fields_do_not_crash(self):
        # отсутствующее поле даёт ошибку, а не исключение
        del self.valid_row["student_email"]
        errors = validators.validate_row(self.valid_row, self.valid_courses)
        self.assertEqual(errors, ["неверный email"])

    def test_row_extra_columns(self):
        # лишние колонки DictReader кладёт под ключ None
        self.valid_row[None] = ["лишнее"]
        self.assertEqual(
            validators.validate_row(self.valid_row, self.valid_courses),
            ["лишние колонки"],
        )

    def test_row_is_not_mutated(self):
        snapshot = copy.deepcopy(self.valid_row)
        validators.validate_row(self.valid_row, self.valid_courses)
        self.assertEqual(self.valid_row, snapshot)


if __name__ == "__main__":
    unittest.main()
