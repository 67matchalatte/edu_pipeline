"""Запускает весь проект с чистого состояния одной командой: python run_all.py"""

import hashlib
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "final"
RESULTS = ROOT / "results"
ENV = {**os.environ, "PYTHONUTF8": "1"}

STEPS = [
    ("create_db.py", "схема базы и справочники"),
    ("batch_load.py", "протокол commit/rollback"),
    ("etl_import.py", "ETL, первый запуск"),
    ("etl_import.py", "ETL, повторный запуск (дублей быть не должно)"),
    ("export_data.py", "report.json и report.xml"),
    ("review_queue.py", "очередь проверки, два pipeline"),
    ("normalize_audit.py", "нормализация журнала"),
    ("demo.py", "класс Enrollment"),
    ("unicode_diagnostics.py", "диагностика кодировок"),
    ("performance_check.py", "замеры timeit"),
]
EXPECTED = [
    "edu.db", "rejected_enrollments.csv", "etl_report.txt", "report.json", "report.xml",
    "pipeline_comparison.md", "before_after.csv", "expected_actual.csv",
    "transaction_protocol.txt", "diagnostic_table.csv", "performance.txt", "tests_green_log.txt",
]


def snapshot(folder: Path) -> dict[str, str]:
    """Контрольные суммы файлов папки (для проверки, что исходники не изменились)."""

    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(folder.iterdir()) if p.is_file()}


def run(command: list[str]) -> subprocess.CompletedProcess:
    """Запускает команду в папке проекта и возвращает результат."""

    return subprocess.run(command, cwd=ROOT, env=ENV, capture_output=True,
                          text=True, encoding="utf-8", errors="replace")


def main() -> int:
    """Удаляет results, выполняет все шаги и печатает итоговый чек-лист."""

    before = snapshot(DATA)
    shutil.rmtree(RESULTS, ignore_errors=True)
    failed = False

    for number, (script, title) in enumerate(STEPS, start=1):
        result = run([sys.executable, script])
        status = "OK" if result.returncode == 0 else "ОШИБКА"
        print(f"[{number:2}] {script:24} {title}: {status}")
        if result.returncode != 0:
            print(result.stderr.strip()[-600:])
            failed = True

    tests = run([sys.executable, "-m", "unittest", "-v", "test_validators", "test_enrollment", "test_report"])
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "tests_green_log.txt").write_text(tests.stderr, encoding="utf-8")
    summary = [line for line in tests.stderr.splitlines() if line.startswith(("Ran", "OK", "FAILED"))]
    print(f"[11] unittest: {' | '.join(summary)}")
    failed |= tests.returncode != 0

    notebook = run([sys.executable, "-m", "jupyter", "nbconvert", "--to", "notebook",
                    "--execute", "report_enrollments.ipynb", "--inplace"])
    if notebook.returncode == 0:
        print("[12] report_enrollments.ipynb: выполнен (Run All)")
    else:
        print("[12] report_enrollments.ipynb: не выполнен автоматически (нет Jupyter?).")
        print("     Установите: python -m pip install notebook, либо откройте тетрадь и нажмите Run All.")

    print("\nЧек-лист results/:")
    for name in EXPECTED:
        print(f"  {'есть' if (RESULTS / name).exists() else 'НЕТ '} {name}")
    report = RESULTS / "etl_report.txt"
    if report.exists():
        print("\nETL:", " | ".join(report.read_text(encoding="utf-8").splitlines()[:4]))
    unchanged = snapshot(DATA) == before and not (DATA / "__pycache__").exists()
    print(f"Исходные файлы в data/final не изменены: {unchanged}")
    return 1 if failed or not unchanged else 0


if __name__ == "__main__":
    sys.exit(main())
