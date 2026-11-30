"""Этап 4. Параметризованные запросы к edu.db."""

import sqlite3


def add_enrollment(conn: sqlite3.Connection, row: tuple) -> None:
    """Добавляет одну заявку и фиксирует транзакцию.

    Args:
        conn: открытое соединение.
        row: (enrollment_id, student_email, course_code, status,
              created_date, duration_hours, format).
    """

    conn.execute("INSERT INTO enrollments VALUES (?, ?, ?, ?, ?, ?, ?)", row)
    conn.commit()


def get_by_status(conn: sqlite3.Connection, status: str) -> list[tuple]:
    """Возвращает заявки с заданным статусом."""

    return conn.execute(
        "SELECT enrollment_id, student_email, course_code FROM enrollments "
        "WHERE status = ? ORDER BY created_date, enrollment_id",
        (status,),
    ).fetchall()


def count_by_course(conn: sqlite3.Connection) -> list[tuple]:
    """Считает заявки по курсам (JOIN со справочником)."""

    return conn.execute(
        "SELECT c.course_code, c.title, COUNT(*) FROM enrollments e "
        "JOIN courses c ON c.course_code = e.course_code "
        "GROUP BY c.course_code, c.title ORDER BY COUNT(*) DESC, c.course_code"
    ).fetchall()


def find_by_student(conn: sqlite3.Connection, email: str) -> list[tuple]:
    """Возвращает заявки студента с его ФИО (JOIN со справочником)."""

    return conn.execute(
        "SELECT s.full_name, e.enrollment_id, e.course_code, e.status "
        "FROM enrollments e JOIN students s ON s.student_email = e.student_email "
        "WHERE e.student_email = ? ORDER BY e.enrollment_id",
        (email,),
    ).fetchall()
