"""Этап 6. Демонстрация класса Enrollment."""

from enrollment import Enrollment


def main() -> None:
    """Показывает допустимые и запрещённые переходы и защиту журнала."""

    e = Enrollment("EDU-202609-0001", "ivanov@example.com", "PY-100")
    print("Создана:", e)

    e.status = "on_review"
    e.status = "enrolled"
    print("После двух переходов:", e)

    try:
        e.status = "new"
    except ValueError as error:
        print("Запрещённый переход:", error)

    try:
        e.status = "paused"
    except ValueError as error:
        print("Неизвестный статус:", error)

    try:
        e.enrollment_id = "EDU-999999-9999"
    except AttributeError as error:
        print("Номер менять нельзя:", error)

    copy = e.history()
    copy.clear()
    print("Журнал после clear() копии:", len(e.history()), "записи")
    for entry in e.history():
        print(" ", entry["at"], entry["old"], "->", entry["new"])


if __name__ == "__main__":
    main()