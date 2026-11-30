"""Этап 4. Схема базы данных edu.db и загрузка справочников."""

import csv
import sqlite3
from pathlib import Path

DATA = Path(__file__).with_name("data") / "final"
RESULTS = Path(__file__).with_name("results")
DB_PATH = RESULTS / "edu.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS students (
    student_email   TEXT PRIMARY KEY,
    full_name       TEXT NOT NULL,
    phone           TEXT,
    registered_date TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS courses (
    course_code    TEXT PRIMARY KEY,
    title          TEXT NOT NULL,
    price_rub      INTEGER NOT NULL CHECK (price_rub >= 0),
    default_format TEXT NOT NULL CHECK (default_format IN ('online', 'offline'))
);
CREATE TABLE IF NOT EXISTS enrollments (
    enrollment_id  TEXT PRIMARY KEY,
    student_email  TEXT NOT NULL REFERENCES students (student_email),
    course_code    TEXT NOT NULL REFERENCES courses (course_code),
    status         TEXT NOT NULL
        CHECK (status IN ('new', 'on_review', 'enrolled', 'completed', 'cancelled')),
    created_date   TEXT NOT NULL,
    duration_hours REAL NOT NULL CHECK (duration_hours > 0),
    format         TEXT NOT NULL CHECK (format IN ('online', 'offline'))
);
"""


def connect(path) -> sqlite3.Connection:
    """Открывает базу и включает проверку внешних ключей."""

    conn = sqlite3.connect(path)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def create_schema(conn: sqlite3.Connection) -> None:
    """Создаёт таблицы, если их ещё нет."""

    conn.executescript(SCHEMA)


def read_csv(name: str) -> list[dict]:
    """Читает справочник из data/final."""

    with (DATA / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def load_reference(conn: sqlite3.Connection) -> None:
    """Загружает студентов и курсы (повторный запуск дублей не создаёт)."""

    students = [
        (r["student_email"], r["full_name"], r["phone"], r["registered_date"])
        for r in read_csv("students.csv")
    ]
    courses = [
        (r["course_code"], r["title"], int(r["price_rub"]), r["default_format"])
        for r in read_csv("courses.csv")
    ]
    conn.executemany("INSERT OR IGNORE INTO students VALUES (?, ?, ?, ?)", students)
    conn.executemany("INSERT OR IGNORE INTO courses VALUES (?, ?, ?, ?)", courses)
    conn.commit()


def main() -> None:
    """Создаёт results/edu.db со схемой и справочниками."""

    RESULTS.mkdir(exist_ok=True)
    conn = connect(DB_PATH)
    try:
        create_schema(conn)
        load_reference(conn)
        for table in ("students", "courses", "enrollments"):
            count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            print(f"{table}: {count} строк")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
