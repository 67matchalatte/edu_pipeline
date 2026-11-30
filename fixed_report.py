"""Исправленный модуль отчётности (исходный data/final/buggy_report.py не изменён)."""

import sqlite3
from collections import Counter
from contextlib import closing
from pathlib import Path


def load_enrollments(db_path: str | Path) -> list[tuple]:
    """Возвращает список кортежей (enrollment_id, status, duration_hours).

    База открывается только для чтения, поэтому несуществующий файл
    не создаётся заново, а соединение закрывается всегда.

    Raises:
        sqlite3.OperationalError: если файл базы не найден.
    """
    uri = f"{Path(db_path).resolve().as_uri()}?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as conn:
        return conn.execute(
            "SELECT enrollment_id, status, duration_hours FROM enrollments"
        ).fetchall()


def average_duration(rows: list[tuple]) -> float | None:
    """Средняя длительность по записям; пустые значения пропускаются.

    Returns:
        Среднее значение или None, если данных нет.
    """
    hours = [row[2] for row in rows if row[2] is not None]
    return sum(hours) / len(hours) if hours else None


def top_courses(rows: list[tuple], limit: int = 3) -> list[tuple[str, int]]:
    """Топ курсов по числу заявок (самые популярные первыми).

    Args:
        rows: кортежи, где первый элемент это код курса.
        limit: сколько курсов вернуть (отрицательное значение считается нулём).
    """
    counts = Counter(row[0] for row in rows)
    ordered = sorted(counts.items(), key=lambda pair: (-pair[1], pair[0]))
    return ordered[:max(limit, 0)]


def find_by_status(rows: list[tuple], status: str) -> list[tuple]:
    """Все заявки с заданным статусом; исходный список не изменяется."""
    return [row for row in rows if row[1] == status]


def report_line(enrollment_id: object, status: object) -> str:
    """Строка отчёта; работает и с нестроковыми значениями из внешнего файла."""
    return f"Заявка {enrollment_id} в статусе {status}"
