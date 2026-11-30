"""Этап 6. Класс заявки с историей изменения статуса."""

from datetime import datetime

STATUSES = {"new", "on_review", "enrolled", "completed", "cancelled"}

# Допущение: в задании переходы не заданы, поэтому описаны здесь одним словарём.
ALLOWED_TRANSITIONS: dict[str, set[str]] = {
    "new": {"on_review", "cancelled"},
    "on_review": {"enrolled", "cancelled"},
    "enrolled": {"completed", "cancelled"},
    "completed": set(),
    "cancelled": set(),
}


class Enrollment:
    """Заявка на обучение: статус меняется только по разрешённым переходам.

    Внутренний журнал изменений снаружи недоступен: history() отдаёт копию.
    """

    def __init__(self, enrollment_id: str, student_email: str, course_code: str,
                 status: str = "new") -> None:
        """Создаёт заявку.

        Args:
            enrollment_id: номер заявки (после создания не меняется).
            student_email: e-mail студента.
            course_code: код курса.
            status: начальный статус, один из STATUSES.

        Raises:
            ValueError: если начальный статус неизвестен.
        """
        if status not in STATUSES:
            raise ValueError(f"неизвестный статус: {status}")
        self._enrollment_id = enrollment_id
        self.student_email = student_email
        self.course_code = course_code
        self._status = status
        self._history: list[dict[str, str]] = []

    @property
    def enrollment_id(self) -> str:
        """Номер заявки (только чтение)."""
        return self._enrollment_id

    @property
    def status(self) -> str:
        """Текущий статус заявки."""
        return self._status

    @status.setter
    def status(self, new_status: str) -> None:
        """Меняет статус и записывает изменение в журнал.

        Raises:
            ValueError: если статус неизвестен или переход запрещён.
        """
        if new_status not in STATUSES:
            raise ValueError(f"неизвестный статус: {new_status}")
        if new_status not in ALLOWED_TRANSITIONS[self._status]:
            raise ValueError(f"переход {self._status} -> {new_status} запрещён")
        self._history.append({
            "at": datetime.now().isoformat(timespec="seconds"),
            "old": self._status,
            "new": new_status,
        })
        self._status = new_status

    def history(self) -> list[dict[str, str]]:
        """Возвращает КОПИЮ журнала изменений статуса."""
        return [dict(entry) for entry in self._history]

    def __repr__(self) -> str:
        return f"Enrollment({self._enrollment_id!r}, status={self._status!r})"