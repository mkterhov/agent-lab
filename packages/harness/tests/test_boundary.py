"""The harness must stay reusable: no imports from the lab's own code."""

import ast
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src" / "lab_harness"
FORBIDDEN = ("agent_lab",)


def imported_modules(path: Path) -> set[str]:
    modules: set[str] = set()
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.Import):
            modules.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            modules.add(node.module)
    return modules


def test_harness_does_not_import_the_lab() -> None:
    offenders = {
        str(path.relative_to(SRC)): sorted(
            m for m in imported_modules(path) if m.split(".")[0] in FORBIDDEN
        )
        for path in SRC.rglob("*.py")
    }
    assert {file: mods for file, mods in offenders.items() if mods} == {}


def test_package_imports() -> None:
    import lab_harness

    assert lab_harness.__version__


def test_version_matches_pyproject() -> None:
    import tomllib

    import lab_harness

    pyproject = tomllib.loads((SRC.parents[1] / "pyproject.toml").read_text())
    assert lab_harness.__version__ == pyproject["project"]["version"]
