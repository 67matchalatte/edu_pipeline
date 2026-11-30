================================================================
 ПРОЕКТ edu_pipeline: обработка заявок платформы «НОРД-Класс»
 Инструкция запуска простым языком
================================================================

О ЧЁМ ЭТОТ ПРОЕКТ

Платформа принимает заявки студентов на курсы. Внешний оператор присылает
«сырой» файл: в нём есть и правильные строки, и ошибочные. Проект проверяет
каждую строку и объясняет каждый отказ, загружает хорошие заявки в базу
данных, строит аналитический отчёт, выгружает итоги двум внешним системам
(одна принимает JSON, другая XML) и сопровождается автоматическими тестами.

Проект разбит на 7 этапов, как в задании: отчёт в Jupyter, очередь проверки,
валидаторы и нормализация журнала, база данных с транзакциями, ETL и обмен
данными, класс заявки с историей, тесты с разбором дефектов и кодировками.

ЧТО НУЖНО ДЛЯ ЗАПУСКА

1. Python 3.10 или новее (в Windows при установке отметьте "Add Python to PATH").
2. Скрипты проекта работают на стандартной библиотеке Python.
   Для аналитического отчёта (report_enrollments.ipynb) нужны pandas и notebook.

   Подготовка окружения (PowerShell, из папки проекта):
      python -m venv .venv
      .venv\Scripts\activate
      python -m pip install -r requirements.txt

ВАЖНО ПРО ИСХОДНЫЕ ДАННЫЕ

Файлы в папке data/final/ это исходники. Проект их НИКОГДА не меняет
(run_all.py в конце это проверяет). Все результаты появляются в папке results/.
Если results/ удалить, при следующем запуске всё пересоздастся само.

КАК ЗАПУСТИТЬ С ЧИСТОГО СОСТОЯНИЯ (одна команда)

      python run_all.py

Он сам удалит results/, выполнит все шаги по порядку, сохранит лог тестов
в results/tests_green_log.txt, выполнит отчёт-тетрадь (если установлен Jupyter),
покажет чек-лист файлов и проверит, что data/final не изменилась.

ТЕ ЖЕ ШАГИ ПО ОТДЕЛЬНОСТИ

   python create_db.py            схема edu.db и справочники студентов и курсов
   python batch_load.py           протокол commit/rollback (results/transaction_protocol.txt)
   python etl_import.py           проверка заявок и загрузка в базу; rejected_enrollments.csv
                                  и etl_report.txt. Можно запускать много раз: дублей не будет
   python export_data.py          report.json и report.xml, сверка между собой,
                                  разбор «неправильных» внешних ответов (пустой, HTML, битый JSON)
   python review_queue.py         очередь проверки двумя способами, доказательство совпадения
   python normalize_audit.py      чистка журнала: before_after.csv, expected_actual.csv
   python demo.py                 класс Enrollment: переходы статуса, защита журнала
   python unicode_diagnostics.py  таблица диагностики кодировок CP1251 и UTF-8
   python performance_check.py    замеры timeit: results/performance.txt
   python -m unittest -v test_validators test_enrollment test_report
                                  46 тестов, в конце должно быть OK
   Отчёт: открыть report_enrollments.ipynb, Restart Kernel, затем Run All.

КОНТРОЛЬНЫЕ ЦИФРЫ (что должно получиться)

   ETL:           прочитано 19, принято 10, отклонено 9 (8 ошибочных строк и 1 дубликат);
                  у каждой отклонённой строки есть причина.
   Повтор ETL:    новых строк 0, уже были в базе 10, в базе по-прежнему 10 заявок.
   Транзакции:    пакет с ошибкой откатился целиком (было 1 строка, внутри транзакции 3,
                  после rollback снова 1); тот же пакет без ошибки зафиксирован (3 строки).
   Выгрузки:      строк агрегата 8; JSON и XML совпадают со внутренней структурой.
   Внешний ответ: пустой ответ и HTML вместо JSON отсекаются ДО json.loads.
   Очередь:       7 заявок; оба способа дают одинаковый результат, данные не изменены.
   Журнал:        8 строк, все разобраны; в expected_actual.csv несовпадений 0.
   Кодировки:     CP1251-файл после перекодирования совпадает с эталоном UTF-8.
   Тесты:         46 тестов (22 + 11 + 13), статус OK.
   Отчёт:         19 заявок, 8 некорректных, 10 готовы к загрузке, средняя длительность 38,7 ч.

ЧТО ГДЕ ЛЕЖИТ

Код (корень проекта):
   run_all.py                           запуск всего проекта одной командой
   report_enrollments.ipynb             этап 1: аналитический отчёт с выводами
   review_queue.py                      этап 2: очередь проверки, два pipeline
   validators.py, normalize_audit.py    этап 3: проверка заявок и чистка журнала
   create_db.py, queries.py, batch_load.py   этап 4: база данных и транзакции
   etl_import.py, export_data.py        этап 5: ETL, JSON и XML, внешние ответы
   enrollment.py, demo.py               этап 6: класс заявки с историей
   fixed_report.py                      этап 7: исправленный модуль отчётности
   test_validators.py (22), test_enrollment.py (11), test_report.py (13)   этап 7: тесты
   unicode_diagnostics.py, performance_check.py   этап 7: кодировки и замеры
   requirements.txt                     зависимости (pandas, notebook)

Документы (корень проекта):
   schema_notes.md, exchange_scheme.md, class_diagram.md, incident_report.md,
   encoding_report.md, README.txt

Результаты (results/, создаётся автоматически):
   edu.db, rejected_enrollments.csv, etl_report.txt, report.json, report.xml,
   pipeline_comparison.md, before_after.csv, expected_actual.csv,
   transaction_protocol.txt, diagnostic_table.csv, names_converted_utf8.txt,
   performance.txt, tests_green_log.txt

Исходные данные (data/final/, не изменяются):
   enrollments_raw.csv, students.csv, courses.csv, audit_messy.log,
   api_response_error.html, buggy_report.py, names_cp1251.txt, names_utf8.txt

ДОПУЩЕНИЯ (в задании не заданы, приняты здесь)

   - Допустимые статусы: new, on_review, enrolled, completed, cancelled (paused недопустим).
   - Переходы статуса описаны в enrollment.py (ALLOWED_TRANSITIONS).
   - В очередь проверки попадают заявки new и on_review, порядок: created_date, enrollment_id.
   - Очередь строится по сырым данным, без предварительной проверки валидаторами.

