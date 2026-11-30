"""Этап 3. Валидация заявок на обучение.

Порядок правил в validate_row (от общего к частному):
1. Структура строки. Если в строке лишние колонки, значения полей сдвинуты
   и лежат не в своих колонках, поэтому проверять их бессмысленно: строка
   сразу отклоняется с одной причиной.
2. Номер заявки и e-mail. Идентификаторы, без которых заявку нельзя
   вернуть отправителю.
3. Код курса. Проверяется по справочнику, поэтому идёт после формата.
4. Статус, дата, длительность, формат. Независимые друг от друга поля.
Все проверки поля выполняются всегда, чтобы собрать ВСЕ причины отказа,
а не только первую.
"""

import math
import re
from datetime import datetime

ENROLLMENT_ID_RE = re.compile(
    r"^(?P<prefix>EDU)-(?P<period>\d{6})-(?P<number>\d{4})$"
)

EMAIL_RE = re.compile(
    r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
)

DATE_FORMAT = "%Y-%m-%d"

VALID_STATUSES = {
    "new",
    "enrolled",
    "on_review",
    "completed",
    "cancelled",
}

VALID_FORMATS = {
    "online",
    "offline",
}


def validate_enrollment_id(value: str | None) -> bool:
    """Проверяет номер заявки формата EDU-ГГГГММ-NNNN.

    Args:
        value: проверяемое значение (допускается None).

    Returns:
        True, если номер корректен.
    """
    match = ENROLLMENT_ID_RE.fullmatch((value or "").strip())

    if not match:
        return False

    period = match.group("period")

    year = int(period[:4])
    month = int(period[4:6])

    return 1 <= month <= 12 and year > 2000


def validate_email(value: str | None) -> bool:
    """Проверяет e-mail.

    Args:
        value: проверяемое значение (допускается None).

    Returns:
        True, если e-mail корректен.
    """
    return bool(EMAIL_RE.fullmatch((value or "").strip()))


def validate_course(value: str | None, valid_courses: set[str]) -> bool:
    """Проверяет, что курс есть в справочнике.

    Args:
        value: код курса (допускается None).
        valid_courses: множество кодов из courses.csv.

    Returns:
        True, если курс существует.
    """
    return (value or "").strip() in valid_courses


def validate_status(value: str | None) -> bool:
    """Проверяет статус заявки.

    Args:
        value: проверяемый статус (допускается None).

    Returns:
        True, если статус входит в список допустимых.
    """
    return (value or "").strip() in VALID_STATUSES


def validate_date(value: str | None) -> bool:
    """Проверяет дату формата ГГГГ-ММ-ДД.

    Args:
        value: проверяемая дата (допускается None).

    Returns:
        True, если такая дата существует в календаре.
    """
    try:
        datetime.strptime((value or "").strip(), DATE_FORMAT)
        return True

    except ValueError:
        return False


def validate_duration(value: str | None) -> bool:
    """Проверяет длительность курса в часах.

    Args:
        value: проверяемое значение (допускается None).

    Returns:
        True, если это конечное число больше нуля.
    """
    try:
        number = float((value or "").strip())

    except ValueError:
        return False

    return math.isfinite(number) and number > 0


def validate_format(value: str | None) -> bool:
    """Проверяет формат обучения.

    Args:
        value: проверяемый формат (допускается None).

    Returns:
        True, если формат online или offline.
    """
    return (value or "").strip() in VALID_FORMATS


def validate_row(row: dict, valid_courses: set[str]) -> list[str]:
    """Возвращает список причин отказа для строки заявки.

    Args:
        row: заявка как словарь (результат csv.DictReader).
        valid_courses: множество кодов курсов из справочника.

    Returns:
        Список причин. Пустой список означает, что строка валидна.
    """
    if row.get(None):
        return ["лишние колонки"]

    errors = []

    if not validate_enrollment_id(row.get("enrollment_id")):
        errors.append("неверный номер заявки")

    if not validate_email(row.get("student_email")):
        errors.append("неверный email")

    if not validate_course(row.get("course_code"), valid_courses):
        errors.append("курс отсутствует в справочнике")

    if not validate_status(row.get("status")):
        errors.append("неверный статус")

    if not validate_date(row.get("created_date")):
        errors.append("неверная дата")

    if not validate_duration(row.get("duration_hours")):
        errors.append("неверная длительность")

    if not validate_format(row.get("format")):
        errors.append("неверный формат")

    return errors
