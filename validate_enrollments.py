"""Проверка заявок из enrollments_raw.csv."""

import csv
from pathlib import Path

from validators import validate_row

DATA = Path(__file__).with_name("data") / "final"


def load_courses():
    """Загружает допустимые коды курсов."""

    with (DATA / "courses.csv").open(
        encoding="utf-8-sig",
        newline=""
    ) as f:
        reader = csv.DictReader(f)
        return {
            row["course_code"]
            for row in reader
        }


def load_enrollments():
    """
    Загружает заявки.

    Restkey позволяет сохранить лишние поля
    поврежденной строки в отдельный ключ.
    """

    with (DATA / "enrollments_raw.csv").open(
        encoding="utf-8-sig",
        newline=""
    ) as f:
        return list(
            csv.DictReader(
                f,
                restkey=None
            )
        )


def main():

    valid_courses = load_courses()

    rows = load_enrollments()

    valid_count = 0
    invalid_count = 0

    print("Проверка заявок")
    print("-" * 60)

    for row in rows:

        errors = validate_row(
            row,
            valid_courses
        )

        enrollment_id = row.get(
            "enrollment_id",
            "<нет номера>"
        )

        if errors:
            invalid_count += 1

            print(
                f"{enrollment_id} -> "
                f"{'; '.join(errors)}"
            )

        else:
            valid_count += 1

            print(f"{enrollment_id} -> OK")

    print("\nИтог:")
    print(f"Валидных: {valid_count}")
    print(f"Некорректных: {invalid_count}")
    print(f"Всего строк: {len(rows)}")


if __name__ == "__main__":
    main()

