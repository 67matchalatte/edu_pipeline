"""Этап 4. Пакетная загрузка и протокол commit/rollback."""

import sqlite3
from pathlib import Path

from create_db import connect, create_schema, load_reference
from queries import add_enrollment

RESULTS = Path(__file__).with_name("results")
PROTOCOL = RESULTS / "transaction_protocol.txt"

INSERT_SQL = "INSERT INTO enrollments VALUES (?, ?, ?, ?, ?, ?, ?)"


def count_enrollments(conn: sqlite3.Connection) -> int:
    """Возвращает число заявок в таблице."""

    return conn.execute("SELECT COUNT(*) FROM enrollments").fetchone()[0]


def load_batch(conn: sqlite3.Connection, rows: list[tuple]) -> int:
    """Атомарно загружает пакет: либо все строки, либо ни одной.

    Returns:
        Число загруженных строк. При ошибке откатывает и пробрасывает её.
    """

    try:
        conn.executemany(INSERT_SQL, rows)
        conn.commit()
    except sqlite3.Error:
        conn.rollback()
        raise
    return len(rows)


def run_protocol() -> list[str]:
    """Доказывает атомарность на базе в памяти и возвращает строки протокола."""

    conn = connect(":memory:")
    create_schema(conn)
    load_reference(conn)

    first = ("EDU-202609-0001", "ivanov@example.com", "PY-100", "enrolled", "2026-09-14", 36, "online")
    good = [
        ("EDU-202609-0002", "petrova@example.com", "DA-200", "completed", "2026-09-15", 48, "offline"),
        ("EDU-202609-0003", "sidorov.anatoliy@example.com", "PY-100", "cancelled", "2026-09-15", 36, "online"),
    ]
    bad = ("EDU-202609-0004", "ivanov@example.com", "XX-999", "new", "2026-09-16", 24, "online")
    log = []

    add_enrollment(conn, first)
    log.append(f"1. Вставлена одна запись и зафиксирована: строк в таблице {count_enrollments(conn)}")
    assert count_enrollments(conn) == 1

    try:
        conn.executemany(INSERT_SQL, good + [bad])
    except sqlite3.IntegrityError as error:
        inside = count_enrollments(conn)
        log.append(f"2. Пакет из 3 строк упал на третьей: {error}")
        log.append(f"3. До отката в транзакции видно строк: {inside} (две вставились частично)")
        conn.rollback()
    after = count_enrollments(conn)
    log.append(f"4. После rollback строк: {after}. Частичных изменений нет")
    assert inside == 3 and after == 1

    load_batch(conn, good)
    log.append(f"5. Пакет без ошибки загружен и зафиксирован (commit): строк {count_enrollments(conn)}")
    assert count_enrollments(conn) == 3

    conn.close()
    return log


def main() -> None:
    """Запускает протокол, печатает его и сохраняет в results."""

    RESULTS.mkdir(exist_ok=True)
    log = run_protocol()
    print("\n".join(log))
    PROTOCOL.write_text("\n".join(log) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
    