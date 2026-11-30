# Диаграмма класса Enrollment

## Класс

```mermaid
classDiagram
    class Enrollment {
        -str _enrollment_id
        -str _status
        -list _history
        +str student_email
        +str course_code
        +enrollment_id : str  «только чтение»
        +status : str  «property с проверкой переходов»
        +history() list  «копия журнала»
    }
```

Приватные поля (`_status`, `_history`) снаружи не меняются: статус меняется через setter, журнал отдаётся копией.

## Допустимые переходы статуса

```mermaid
stateDiagram-v2
    [*] --> new
    new --> on_review
    new --> cancelled
    on_review --> enrolled
    on_review --> cancelled
    enrolled --> completed
    enrolled --> cancelled
    completed --> [*]
    cancelled --> [*]
```

| Из статуса | Разрешено перейти в |
|---|---|
| `new` | `on_review`, `cancelled` |
| `on_review` | `enrolled`, `cancelled` |
| `enrolled` | `completed`, `cancelled` |
| `completed`, `cancelled` | никуда (конечные) |

Допущение: правила переходов в задании не заданы, они описаны словарём `ALLOWED_TRANSITIONS` в `enrollment.py`.

## Запись журнала

Каждое успешное изменение статуса добавляет словарь: `at` (время), `old` (было), `new` (стало). Неудачная попытка (запрещённый переход, неизвестный статус) в журнал не попадает.