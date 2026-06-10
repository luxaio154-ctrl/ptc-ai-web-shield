"""Command-line entry point for PTC AI Web Shield.

This wrapper lets users run `python scanner.py` from the project root while the
scanner implementation stays in `src/scanner`.
"""

from pathlib import Path
import json
import os
import sys


PROJECT_DIR = Path(__file__).resolve().parent
VENV_PYTHON = PROJECT_DIR / "venv" / "Scripts" / "python.exe"

if VENV_PYTHON.exists() and Path(sys.executable).resolve() != VENV_PYTHON.resolve():
    os.execv(str(VENV_PYTHON), [str(VENV_PYTHON), str(Path(__file__).resolve()), *sys.argv[1:]])

SRC_DIR = PROJECT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from scanner import run_scan  # noqa: E402


def _enable_utf8_stdout() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")


def main() -> None:
    _enable_utf8_stdout()
    url = sys.argv[1] if len(sys.argv) > 1 else "https://www.psu.ac.th"
    print(f"กำลังสแกน: {url}")
    result = run_scan(url)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
