"""Этап 3. Нормализация журнала операторов."""

import csv
import re
from pathlib import Path

DATA = Path(__file__).with_name("data") / "final" / "audit_messy.log"
RESULTS = Path(__file__).with_name("results")

BEFORE_AFTER = RESULTS / "before_after.csv"
EXPECTED_ACTUAL = RESULTS / "expected_actual.csv"


AUDIT_LINE_RE = re.compile(
    r"(?P<level>INFO|WARNING|ERROR)\s*,+\s*"
    r"(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\s*,+\s*"
    r"(?P<message>.*)"
)

QUOTES_RE = re.compile(
    r"([\"'])((?:(?!\1).)*)\1"
)

MULTI_SPACE_RE = re.compile(r"\s+")
MULTI_COMMA_RE = re.compile(r"\s*,(?:\s*,)+")


EXPECTED_CASES = [
    # (описание, строка журнала, ожидаемый результат parse_line)
    (
        "двойные запятые и кавычки '...' и \"...\"",
        "INFO  ,,  2026-10-01 09:14:03 ,  заявка 'EDU-202609-0001'  переведена в статус \"enrolled\"",
        ("INFO", "2026-10-01 09:14:03", "заявка «EDU-202609-0001» переведена в статус «enrolled»"),
    ),
    (
        "кавычки-ёлочки сохраняются",
        "WARNING , 2026-10-06 10:31:09 ,  неизвестный код курса  «XX-999»",
        ("WARNING", "2026-10-06 10:31:09", "неизвестный код курса «XX-999»"),
    ),
    (
        "табуляции",
        "INFO\t,\t2026-10-01 09:14:03\t,\tзаявка\t'EDU-1'  принята",
        ("INFO", "2026-10-01 09:14:03", "заявка «EDU-1» принята"),
    ),
    (
        "граница: запятая внутри кавычек сохраняется",
        'ERROR ,2026-10-08 19:22:48 , адрес "a@b,com"',
        ("ERROR", "2026-10-08 19:22:48", "адрес «a@b,com»"),
    ),
    (
        "граница: апостроф внутри двойных кавычек",
        'INFO,2026-10-01 09:14:03,он сказал "it\'s ok"',
        ("INFO", "2026-10-01 09:14:03", "он сказал «it's ok»"),
    ),
    ("ошибка: строка без структуры", "RANDOM TEXT", None),
    ("ошибка: нет времени", "INFO,,2026", None),
    ("ошибка: неизвестный уровень", "DEBUG,2026-10-01 09:14:03,сообщение", None),
]


def normalize_message(message: str) -> str:
    """Нормализует текст сообщения."""

    message = QUOTES_RE.sub(
        lambda m: f"«{m.group(2)}»",
        message
    )

    # типографские кавычки “ ” тоже приводим к «»
    message = message.replace("“", "«")
    message = message.replace("”", "»")

    message = MULTI_COMMA_RE.sub(", ", message)

    message = MULTI_SPACE_RE.sub(
        " ",
        message
    )

    return message.strip()


def parse_line(line: str):
    """Разбирает строку журнала."""

    match = AUDIT_LINE_RE.fullmatch(
        line.strip()
    )

    if not match:
        return None

    return (
        match.group("level"),
        match.group("timestamp"),
        normalize_message(
            match.group("message")
        )
    )


def write_expected_actual() -> int:
    """Прогоняет EXPECTED_CASES через parse_line и записывает expected_actual.csv.

    Returns:
        Количество случаев, где ожидаемое не совпало с фактическим.
    """

    failed = 0

    with EXPECTED_ACTUAL.open(
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        writer = csv.writer(file)

        writer.writerow(
            [
                "case",
                "input",
                "expected",
                "actual",
                "match",
            ]
        )

        for description, line, expected in EXPECTED_CASES:

            actual = parse_line(line)
            match = actual == expected
            failed += not match

            writer.writerow(
                [
                    description,
                    line,
                    expected,
                    actual,
                    match,
                ]
            )

    return failed


def main():
    """Нормализует журнал, пишет before_after.csv и expected_actual.csv."""

    RESULTS.mkdir(exist_ok=True)

    with DATA.open(
        encoding="utf-8-sig"
    ) as file:

        source_lines = [
            line.rstrip("\r\n")
            for line in file
            if line.strip()
        ]

    parsed_lines = []

    with BEFORE_AFTER.open(
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        writer = csv.writer(file)

        writer.writerow(
            [
                "line_no",
                "before",
                "after",
            ]
        )

        for number, line in enumerate(
            source_lines,
            start=1
        ):

            parsed = parse_line(line)

            if parsed:
                after = ", ".join(parsed)
            else:
                after = "НЕ РАЗОБРАНО"

            writer.writerow(
                [
                    number,
                    line,
                    after,
                ]
            )

            parsed_lines.append(parsed)

    failed = write_expected_actual()

    success = sum(
        parsed is not None
        for parsed in parsed_lines
    )

    print(f"Строк в журнале: {len(source_lines)}")
    print(f"Успешно разобрано: {success}")
    print(f"Файл: {BEFORE_AFTER.name}")
    print(f"Файл: {EXPECTED_ACTUAL.name} (несовпадений: {failed})")


if __name__ == "__main__":
    main()
