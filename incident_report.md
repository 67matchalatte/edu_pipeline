# Разбор дефектов buggy_report.py

Исходный файл `data/final/buggy_report.py` не изменялся. Цикл для каждого дефекта:
**воспроизведение → исправление в `fixed_report.py` → регрессионный тест в `test_report.py`**.
Воспроизведение: модуль подключался через `importlib.util.spec_from_file_location`, без правки файла.

| № | Функция | Симптом (воспроизведение) | Причина | Исправление | Регрессионный тест |
|---|---|---|---|---|---|
| 1 | `load_enrollments` | на несуществующий путь создаётся пустой файл `missing.db`, ошибка `no such table: enrollments`; соединение не закрывается явно | `sqlite3.connect` создаёт файл, `close()` не вызывается | открытие через URI `mode=ro`, `closing(...)` | `test_load_missing_db_does_not_create_file`, `test_load_closes_connection` |
| 2 | `average_duration` | `[]` даёт `ZeroDivisionError`; значение `None` даёт `TypeError` | деление на `len(rows)` без проверки, сложение с `None` | пропуск `None`, при отсутствии данных результат `None` | `test_average_empty_returns_none`, `test_average_skips_none_values` |
| 3 | `top_courses` | для курсов PY-100 (3), DA-200 (1) при `limit=1` возвращается DA-200; `limit=-1` отдаёт срез «без последнего» | сортировка по возрастанию, срез с отрицательным пределом | сортировка по убыванию с порядком по коду при равенстве, `max(limit, 0)` | `test_top_courses_most_popular_first`, `test_top_courses_ties_sorted_by_code`, `test_top_courses_limit_boundaries` |
| 4 | `find_by_status` | порядок исходного списка `['B','A','C']` после вызова становится `['C','A','B']` | `rows.sort` меняет входной список | обычная фильтрация без сортировки | `test_find_by_status_does_not_mutate_input` |
| 5 | `report_line` | `report_line(15, "new")` и `report_line(None, "new")` дают `TypeError` | склейка строк через `+` | f-строка | `test_report_line_non_string_values` |

## Результат цикла

- До исправления (те же тесты на `buggy_report.py`): из 13 тестов падают 9 (6 FAIL и 3 ERROR).
- После исправления (`fixed_report.py`): 13 из 13 зелёные.
- Остальные 4 теста проверяют, что штатное поведение не сломано.

## Наблюдение (не исправлялось)

`load_enrollments` возвращает кортежи `(enrollment_id, status, duration_hours)`, а `top_courses` по докстрингу ждёт кортежи, где первым идёт код курса. Если передать вывод одной функции в другую, подсчёт пойдёт по номерам заявок. Контракт функций не менялся, на него нужно ориентироваться при использовании.