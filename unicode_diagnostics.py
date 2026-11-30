"""Этап 7. Диагностика кодировок: names_cp1251.txt и names_utf8.txt."""

import csv
from pathlib import Path

DATA = Path(__file__).with_name("data") / "final"
RESULTS = Path(__file__).with_name("results")
FILES = ["names_cp1251.txt", "names_utf8.txt"]
ENCODINGS = [("utf-8", "strict"), ("utf-8-sig", "strict"), ("cp1251", "strict"),
             ("cp1251", "replace"), ("latin-1", "strict")]


def diagnose(raw: bytes, encoding: str, errors: str, reference: list[str]) -> tuple[str, str]:
    """Читает байты в заданной кодировке и оценивает результат.

    Returns:
        (вердикт, подробности).
    """
    try:
        text = raw.decode(encoding, errors=errors)
    except UnicodeDecodeError as error:
        return "ошибка декодирования", f"байт 0x{raw[error.start]:02x} в позиции {error.start}"
    lines = text.splitlines()
    if lines == reference:
        return "верно", "совпадает с эталоном"
    if lines and lines[0].startswith("\ufeff") and [lines[0][1:]] + lines[1:] == reference:
        return "BOM в начале", "лишний символ \\ufeff перед первым именем"
    return "искажено (mojibake)", f"первая строка: {lines[0]!r}"


def detect_encoding(raw: bytes) -> str:
    """Определяет кодировку: BOM, затем строгий UTF-8, иначе CP1251 (допущение)."""

    if raw.startswith(b"\xef\xbb\xbf"):
        return "utf-8-sig"
    try:
        raw.decode("utf-8")
        return "utf-8"
    except UnicodeDecodeError:
        return "cp1251"


def main() -> None:
    """Строит таблицу диагностики и перекодирует CP1251-файл в UTF-8."""

    raws = {name: (DATA / name).read_bytes() for name in FILES}
    reference = raws["names_utf8.txt"].decode("utf-8-sig").splitlines()

    RESULTS.mkdir(exist_ok=True)
    with (RESULTS / "diagnostic_table.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["file", "bytes", "encoding", "errors", "verdict", "details"])
        for name, raw in raws.items():
            for encoding, errors in ENCODINGS:
                verdict, details = diagnose(raw, encoding, errors, reference)
                writer.writerow([name, len(raw), encoding, errors, verdict, details])
                print(f"{name:18} {encoding:10} {errors:8} -> {verdict}")

    for name, raw in raws.items():
        print(f"detect_encoding({name}) = {detect_encoding(raw)}")

    converted = raws["names_cp1251.txt"].decode("cp1251")
    (RESULTS / "names_converted_utf8.txt").write_text(converted, encoding="utf-8")
    print("После перекодирования совпадает с эталоном:", converted.splitlines() == reference)


if __name__ == "__main__":
    main()
