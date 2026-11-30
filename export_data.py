"""Этап 5. Экспорт агрегатов в JSON и XML и безопасная обработка внешних ответов."""

import json
import xml.etree.ElementTree as ET

from create_db import DATA, DB_PATH, RESULTS, connect

JSON_FILE = RESULTS / "report.json"
XML_FILE = RESULTS / "report.xml"
REQUIRED = ("course_code", "title", "status", "count")


def load_internal() -> list[dict]:
    """SQL-агрегат: число заявок по курсам и статусам (внутренняя модель)."""

    conn = connect(DB_PATH)
    try:
        cursor = conn.execute(
            "SELECT c.course_code, c.title, e.status, COUNT(*) AS count "
            "FROM enrollments e JOIN courses c ON c.course_code = e.course_code "
            "GROUP BY c.course_code, c.title, e.status ORDER BY c.course_code, e.status"
        )
        names = [d[0] for d in cursor.description]
        return [dict(zip(names, row)) for row in cursor.fetchall()]
    finally:
        conn.close()


def export_json(rows: list[dict]) -> None:
    """Записывает агрегат в report.json."""

    with JSON_FILE.open("w", encoding="utf-8") as f:
        json.dump({"rows": rows}, f, ensure_ascii=False, indent=2)


def export_xml(rows: list[dict]) -> None:
    """Записывает тот же агрегат в report.xml."""

    root = ET.Element("report")
    for item in rows:
        node = ET.SubElement(root, "row")
        for key, value in item.items():
            ET.SubElement(node, key).text = str(value)
    ET.indent(root)
    ET.ElementTree(root).write(XML_FILE, encoding="utf-8", xml_declaration=True)


def read_json() -> list[dict]:
    """Читает report.json во внутреннюю структуру."""

    with JSON_FILE.open(encoding="utf-8") as f:
        return json.load(f)["rows"]


def read_xml() -> list[dict]:
    """Читает report.xml во внутреннюю структуру (count снова становится числом)."""

    root = ET.parse(XML_FILE).getroot()
    return [
        {c.tag: int(c.text) if c.tag == "count" else c.text for c in node}
        for node in root.findall("row")
    ]


def parse_external(text: str) -> dict:
    """Проверяет внешний ответ ДО json.loads.

    Returns:
        {"ok": True, "rows": [...]} или {"ok": False, "error": "причина"}.
    """

    if not text or not text.strip():
        return {"ok": False, "error": "пустой ответ"}
    if not text.lstrip().startswith(("{", "[")):
        return {"ok": False, "error": "не JSON (похоже на HTML)"}
    try:
        data = json.loads(text)
    except json.JSONDecodeError as error:
        return {"ok": False, "error": f"некорректный JSON: {error.msg}"}
    rows = data.get("rows") if isinstance(data, dict) else None
    if not isinstance(rows, list):
        return {"ok": False, "error": "нет обязательного поля rows"}
    if any(not isinstance(i, dict) or not set(REQUIRED) <= i.keys() for i in rows):
        return {"ok": False, "error": "в строках нет обязательных полей"}
    return {"ok": True, "rows": rows}


def main() -> None:
    """Экспортирует отчёты, сверяет JSON и XML и проверяет внешние ответы."""

    RESULTS.mkdir(exist_ok=True)
    internal = load_internal()
    export_json(internal)
    export_xml(internal)
    print(f"Строк агрегата: {len(internal)}")
    print("JSON == XML == внутренняя структура:", read_json() == read_xml() == internal)

    html = (DATA / "api_response_error.html").read_text(encoding="utf-8-sig")
    cases = {
        "валидный JSON": JSON_FILE.read_text(encoding="utf-8"),
        "пустой ответ": "",
        "HTML вместо JSON": html,
        "битый JSON": '{"rows": [',
        "нет обязательного поля": '{"total": 3}',
    }
    for name, text in cases.items():
        result = parse_external(text)
        print(f"{name}: {'OK' if result['ok'] else result['error']}")


if __name__ == "__main__":
    main()
