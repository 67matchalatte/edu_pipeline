"""Регрессионные тесты fixed_report.py: по одному тесту на найденный дефект."""

import copy
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest import mock

import fixed_report as report


class TestReport(unittest.TestCase):
    """Регрессионные тесты модуля отчётности."""

    def setUp(self):
        self.rows = [("B-2", "on_review", 36.0), ("A-1", "new", 48.0), ("C-3", "enrolled", 24.0)]
        self.course_rows = [("PY-100",), ("PY-100",), ("PY-100",), ("DA-200",), ("QA-150",), ("QA-150",)]

    # --- дефект 1: загрузка из базы ---

    def test_load_enrollments_reads_rows(self):
        with tempfile.TemporaryDirectory() as folder:
            db = Path(folder) / "test.db"
            with closing(sqlite3.connect(db)) as conn:
                conn.execute("CREATE TABLE enrollments (enrollment_id TEXT, status TEXT, duration_hours REAL)")
                conn.execute("INSERT INTO enrollments VALUES ('A-1', 'new', 36)")
                conn.commit()
            self.assertEqual(report.load_enrollments(db), [("A-1", "new", 36.0)])

    def test_load_missing_db_does_not_create_file(self):
        with tempfile.TemporaryDirectory() as folder:
            db = Path(folder) / "missing.db"
            with self.assertRaises(sqlite3.OperationalError):
                report.load_enrollments(db)
            self.assertFalse(db.exists())

    def test_load_closes_connection(self):
        with mock.patch("fixed_report.sqlite3.connect") as connect:
            report.load_enrollments("any.db")
            connect.return_value.close.assert_called_once()

    # --- дефект 2: средняя длительность ---

    def test_average_normal(self):
        self.assertEqual(report.average_duration(self.rows), 36.0)

    def test_average_empty_returns_none(self):
        self.assertIsNone(report.average_duration([]))

    def test_average_skips_none_values(self):
        self.assertEqual(report.average_duration([("A", "new", 10), ("B", "new", None), ("C", "new", 20)]), 15)

    # --- дефект 3: топ курсов ---

    def test_top_courses_most_popular_first(self):
        self.assertEqual(report.top_courses(self.course_rows, limit=1), [("PY-100", 3)])

    def test_top_courses_ties_sorted_by_code(self):
        self.assertEqual(report.top_courses(self.course_rows)[1:], [("QA-150", 2), ("DA-200", 1)])

    def test_top_courses_limit_boundaries(self):
        self.assertEqual(report.top_courses(self.course_rows, limit=0), [])
        self.assertEqual(report.top_courses(self.course_rows, limit=-1), [])

    # --- дефект 4: изменение исходного списка ---

    def test_find_by_status_does_not_mutate_input(self):
        snapshot = copy.deepcopy(self.rows)
        report.find_by_status(self.rows, "new")
        self.assertEqual(self.rows, snapshot)

    def test_find_by_status_filters(self):
        self.assertEqual(report.find_by_status(self.rows, "new"), [("A-1", "new", 48.0)])
        self.assertEqual(report.find_by_status(self.rows, "closed"), [])

    # --- дефект 5: строка отчёта ---

    def test_report_line_text(self):
        self.assertEqual(report.report_line("A-1", "new"), "Заявка A-1 в статусе new")

    def test_report_line_non_string_values(self):
        self.assertEqual(report.report_line(15, None), "Заявка 15 в статусе None")


if __name__ == "__main__":
    unittest.main()
