"""The practice project is walled off from the lab, in both directions.

It must not import the lab's code (a session started in practice/ should see
an ordinary small app), and the lab's own test run must not collect its tests
(they run through `make practice-test`).
"""

import ast
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PRACTICE = ROOT / "practice"
FORBIDDEN = ("agent_lab", "lab_harness")


def imported_modules(path: Path) -> set[str]:
    modules: set[str] = set()
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.Import):
            modules.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            modules.add(node.module)
    return modules


def test_practice_does_not_import_the_lab() -> None:
    files = sorted(PRACTICE.rglob("*.py"))
    assert files, "practice/ has no Python files"
    offenders = {
        str(path.relative_to(PRACTICE)): sorted(
            m for m in imported_modules(path) if m.split(".")[0] in FORBIDDEN
        )
        for path in files
    }
    assert {file: mods for file, mods in offenders.items() if mods} == {}


def test_lab_test_run_does_not_collect_practice_tests() -> None:
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text())
    testpaths = pyproject["tool"]["pytest"]["ini_options"]["testpaths"]
    assert all(not path.startswith("practice") for path in testpaths)
