"""Этап 2. Очередь проверки заявок.

В очередь попадают заявки со статусами new и on_review.
Порядок: сначала более ранние по created_date, при равенстве по enrollment_id.
"""

import copy
import csv
from collections import Counter, defaultdict, deque
from pathlib import Path

DATA = Path(__file__).with_name("data") / "final"
RESULTS = Path(__file__).with_name("results")

NEEDS_REVIEW = {"new", "on_review"}


def load_rows():
    """Читает заявки из CSV."""

    with (DATA / "enrollments_raw.csv").open(
        encoding="utf-8-sig",
        newline=""
    ) as f:
        return [dict(row) for row in csv.DictReader(f)]


def row_to_item(row):
    """Создает новый словарь для очереди."""

    return {
        "enrollment_id": row["enrollment_id"],
        "student_email": row["student_email"],
        "course_code": row["course_code"],
        "status": row["status"],
        "created_date": row["created_date"],
    }


def pipeline_deque(rows):
    """Вариант через list comprehension; результат это очередь deque."""

    items = [
        row_to_item(row)
        for row in rows
        if row["status"] in NEEDS_REVIEW
    ]

    return deque(
        sorted(
            items,
            key=lambda item: (
                item["created_date"],
                item["enrollment_id"]
            )
        )
    )


def pipeline_functional(rows):
    """Вариант через filter/map/lambda; результат это список."""

    filtered = filter(
        lambda row: row["status"] in NEEDS_REVIEW,
        rows
    )

    mapped = map(row_to_item, filtered)

    return sorted(
        mapped,
        key=lambda item: (
            item["created_date"],
            item["enrollment_id"]
        )
    )


def queue_stats(queue):
    """Статистика очереди: Counter по статусам, defaultdict по курсам."""

    by_status = Counter(
        item["status"]
        for item in queue
    )

    by_course = defaultdict(list)

    for item in queue:
        by_course[item["course_code"]].append(
            item["enrollment_id"]
        )

    return by_status, dict(by_course)


def save_comparison():
    """Создает таблицу сравнения pipeline."""

    RESULTS.mkdir(exist_ok=True)

    lines = [
        "| Свойство | pipeline_deque | pipeline_functional |",
        "| --- | --- | --- |",
        "| Инструменты | list comprehension, deque | filter, map, lambda |",
        "| Тип результата | deque (очередь, берём popleft) | список |",
        "| Читаемость | отбор и преобразование в одном выражении | три отдельных шага, каждый назван |",
        "| Вычисление | список строится сразу | filter и map ленивые |",
        "| Сортировка | created_date, enrollment_id | created_date, enrollment_id |",
        "| Мутация исходных данных | нет (проверено deepcopy) | нет (проверено deepcopy) |",
        "| Результат | одинаковый (проверено сравнением) | одинаковый (проверено сравнением) |",
    ]

    (RESULTS / "pipeline_comparison.md").write_text(
        "\n".join(lines),
        encoding="utf-8"
    )


def main():
    """Запускает оба pipeline, доказывает эквивалентность и неизменность данных."""

    rows = load_rows()
    snapshot = copy.deepcopy(rows)

    queue_a = pipeline_deque(rows)
    queue_b = pipeline_functional(rows)

    equivalent = list(queue_a) == queue_b
    unchanged = rows == snapshot

    assert equivalent, "Pipeline дают разные результаты"
    assert unchanged, "Исходные данные были изменены"

    status_stats, course_stats = queue_stats(queue_b)

    print(f"Всего строк в файле: {len(rows)}")
    print(f"Заявок в очереди проверки: {len(queue_b)}")
    print(f"Pipeline эквивалентны: {equivalent}")
    print(f"Исходные данные не изменены: {unchanged}")

    print("\nОчередь проверки:")

    for item in queue_b:
        print(
            f"{item['created_date']} | "
            f"{item['enrollment_id']} | "
            f"{item['course_code']} | "
            f"{item['status']}"
        )

    print("\nСтатистика по статусам:")
    print(dict(status_stats))

    print("\nЗаявки по курсам:")
    print(course_stats)

    first = queue_a.popleft()
    print(f"\nПервая заявка на проверку: {first['enrollment_id']}")
    print(f"Осталось в очереди: {len(queue_a)}")

    save_comparison()


if __name__ == "__main__":
    main()
