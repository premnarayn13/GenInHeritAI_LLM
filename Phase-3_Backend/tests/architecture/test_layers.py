"""Architecture tests: layering rules (import-linter) and banned patterns check."""

from __future__ import annotations

import pathlib
import re

from importlinter.cli import lint_imports

_APP_ROOT = pathlib.Path(__file__).resolve().parents[2] / "app"

_BANNED_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("print(", re.compile(r"\bprint\s*\(")),
    ("TODO", re.compile(r"\bTODO\b")),
    ("FIXME", re.compile(r"\bFIXME\b")),
    ("bare except:", re.compile(r"except\s*:")),
    ("datetime.now()", re.compile(r"\bdatetime\.now\s*\(")),
    ("time.time()", re.compile(r"\btime\.time\s*\(")),
    ("uuid.uuid4()", re.compile(r"\buuid\.uuid4\s*\(")),
    ("pickle.load", re.compile(r"\bpickle\.load")),
    ("shell=True", re.compile(r"shell\s*=\s*True")),
    ("eval(", re.compile(r"\beval\s*\(")),
    ("exec(", re.compile(r"\bexec\s*\(")),
)

_ALLOWED_INLINE_CLOCK_FILES = frozenset({"clock.py"})


def test_import_linter_contracts_pass() -> None:
    exit_code = lint_imports(
        config_filename=str(_APP_ROOT.parent / "pyproject.toml"),
        no_logo=True,
    )
    assert exit_code == 0


def test_no_banned_patterns_in_app() -> None:
    violations: list[str] = []
    for py_file in _APP_ROOT.rglob("*.py"):
        text = py_file.read_text(encoding="utf-8")
        for label, pat in _BANNED_PATTERNS:
            if label in ("datetime.now()", "time.time()") and py_file.name in _ALLOWED_INLINE_CLOCK_FILES:
                continue
            for lineno, line in enumerate(text.splitlines(), start=1):
                if pat.search(line):
                    violations.append(f"{py_file.relative_to(_APP_ROOT)}:{lineno}: {label}")
    assert not violations, "Banned patterns found:\n" + "\n".join(violations)
