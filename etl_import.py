"""Этап 5. ETL: enrollments_raw.csv -> проверка -> edu.db."""

import csv
from collections import Counter

from batch_load import load_batch
from create_db import DB_PATH, RESULTS, connect, create_schema, load_reference, read_csv
from validators import validate_row

REJECTED = RESULTS / "rejected_enrollments.csv"
REPORT = RESULTS / "etl_report.txt"
DUPLICATE = "дубликат: номер уже встречался в файле"


def extract() -> list[dict]:
    """Extract: читает сырые заявки (лишние поля попадают под ключ None)."""

    return read_csv("enrollments_raw.csv")


def raw_text(row: dict) -> str:
    """Собирает исходную строку заявки обратно в текст для отчёта об отказе."""

    values = [value or "" for key, value in row.items() if key is not None]
    return ",".join(values + (row.get(None) or []))


def to_record(row: dict) -> tuple:
    """Приводит валидную заявку к кортежу для вставки в таблицу."""

    return (
        row["enrollment_id"].strip(),
        row["student_email"].strip(),
        row["course_code"].strip(),
        row["status"].strip(),
        row["created_date"].strip(),
        float(row["duration_hours"]),
        row["format"].strip(),
    )


def validate(rows: list[dict], courses: set[str], existing: set[str]) -> tuple:
    """Validate: делит строки на принятые, отклонённые и уже загруженные.

    Returns:
        (принятые кортежи, отклонённые (строка, номер, причины, исходный текст),
        число уже имевшихся в базе).
    """

    accepted, rejected, skipped, seen = [], [], 0, set()
    for line, row in enumerate(rows, start=2):
        errors = validate_row(row, courses)
        key = (row.get("enrollment_id") or "").strip()
        if not errors and key in seen:
            errors = [DUPLICATE]
        if errors:
            rejected.append((line, key, errors, raw_text(row)))
            continue
        seen.add(key)
        if key in existing:
            skipped += 1
        else:
            accepted.append(to_record(row))
    return accepted, rejected, skipped


def write_rejected(rejected: list[tuple]) -> None:
    """Записывает отклонённые строки с причинами в rejected_enrollments.csv."""

    with REJECTED.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["line", "enrollment_id", "reasons", "raw"])
        for line, key, errors, raw in rejected:
            writer.writerow([line, key, "; ".join(errors), raw])


def write_report(read: int, accepted: int, skipped: int, rejected: list[tuple], total: int) -> str:
    """Формирует etl_report.txt и возвращает его текст."""

    reasons = Counter(error for _, _, errors, _ in rejected for error in errors)
    lines = [
        f"Прочитано: {read}",
        f"Принято: {accepted + skipped} (загружено новых: {accepted}, уже были в базе: {skipped})",
        f"Отклонено: {len(rejected)}",
        "Причины отказа:",
    ]
    lines += [f"  {reason}: {count}" for reason, count in sorted(reasons.items(), key=lambda p: (-p[1], p[0]))]
    lines.append(f"Заявок в базе после загрузки: {total}")
    text = "\n".join(lines) + "\n"
    REPORT.write_text(text, encoding="utf-8")
    return text


def main() -> None:
    """Запускает ETL; повторный запуск дублей в базе не создаёт."""

    RESULTS.mkdir(exist_ok=True)
    conn = connect(DB_PATH)
    try:
        create_schema(conn)
        load_reference(conn)
        courses = {r[0] for r in conn.execute("SELECT course_code FROM courses")}
        existing = {r[0] for r in conn.execute("SELECT enrollment_id FROM enrollments")}
        rows = extract()
        accepted, rejected, skipped = validate(rows, courses, existing)
        load_batch(conn, accepted)
        total = conn.execute("SELECT COUNT(*) FROM enrollments").fetchone()[0]
    finally:
        conn.close()

    write_rejected(rejected)
    print(write_report(len(rows), len(accepted), skipped, rejected, total))


if __name__ == "__main__":
    main()
