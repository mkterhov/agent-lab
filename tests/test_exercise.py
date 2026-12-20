"""`make exercise NAME=...` puts practice/ back at an exercise's starting state.

Every test builds its own small git repo: a practice tree, an answer key under
evals/, a file outside both, and one fixture exercise whose starting state is
the first commit. Nothing here touches the real repo.
"""

import os
import subprocess
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

import pytest

from agent_lab.exercise import ExerciseError, list_exercises, main, restore

NAME = "01-fixture"


def git(root: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@t", *args],
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip()


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def files_under(root: Path, skip: str | None = None) -> dict[str, bytes]:
    """Every file below root (relative path to bytes), optionally skipping one top-level dir."""
    return {
        str(path.relative_to(root)): path.read_bytes()
        for path in sorted(root.rglob("*"))
        if path.is_file() and (skip is None or path.relative_to(root).parts[0] != skip)
    }


# Audit hooks can't be removed once added, so one hook watches whichever folder is set here.
_watched: list[str] = []
_touched: list[str] = []


def _audit(event: str, args: tuple[Any, ...]) -> None:
    if not _watched:
        return
    values = [*args, *(a for arg in args if isinstance(arg, list | tuple) for a in arg)]
    for value in values:
        if isinstance(value, str | os.PathLike):
            path = os.path.abspath(os.fspath(value))
            if path == _watched[0] or path.startswith(_watched[0] + os.sep):
                _touched.append(f"{event} {path}")


sys.addaudithook(_audit)


@contextmanager
def watching(folder: Path) -> Iterator[list[str]]:
    """Record every audited operation (open, listdir, scandir, remove, subprocess...) on folder."""
    _touched.clear()
    _watched[:] = [str(folder)]
    try:
        yield _touched
    finally:
        _watched.clear()


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    root = tmp_path / "lab"
    root.mkdir()
    git(root, "init", "-q")
    write(root / "practice/app/core.py", "def total():\n    return 1\n")
    write(root / "practice/tests/test_core.py", "def test_total():\n    assert True\n")
    write(root / "evals/datasets/practice/01-fixture.jsonl", '{"answer": "secret"}\n')
    write(root / "README.md", "the lab\n")
    git(root, "add", ".")
    git(root, "commit", "-q", "-m", "starting state")
    start = git(root, "rev-parse", "HEAD")
    write(root / f"practice/exercises/{NAME}/README.md", "# Fixture exercise\n")
    write(root / f"practice/exercises/{NAME}/start", start + "\n")
    # A later commit moves the live app past the starting state.
    write(root / "practice/app/core.py", "def total():\n    return 2\n")
    write(root / "practice/app/later.py", "ADDED_LATER = True\n")
    git(root, "add", ".")
    git(root, "commit", "-q", "-m", "exercise brief, and the app moves on")
    return root


def starting_state(root: Path) -> dict[str, bytes]:
    return {
        "app/core.py": b"def total():\n    return 1\n",
        "tests/test_core.py": b"def test_total():\n    assert True\n",
    }


def practice_without_kept_dirs(root: Path) -> dict[str, bytes]:
    files = files_under(root / "practice")
    return {
        path: data
        for path, data in files.items()
        if not path.startswith(("exercises/", ".claude/"))
    }


def test_exercise_restore_undoes_edits_and_removes_stray_files(repo: Path) -> None:
    write(repo / "practice/app/core.py", "def total():\n    return 99  # the human's edit\n")
    write(repo / "practice/app/stray.py", "STRAY = 1\n")
    write(repo / "practice/notes/new.txt", "scratch\n")
    write(repo / "practice/expenses.db", "not really sqlite\n")

    restore(repo, NAME)

    assert practice_without_kept_dirs(repo) == starting_state(repo)
    assert not (repo / "practice/notes").exists()


def test_exercise_restore_keeps_briefs_and_practice_guardrails(repo: Path) -> None:
    write(repo / "practice/.claude/settings.json", '{"permissions": {}}\n')
    briefs = files_under(repo / "practice/exercises")

    restore(repo, NAME)

    assert files_under(repo / "practice/exercises") == briefs
    assert (repo / "practice/.claude/settings.json").read_text() == '{"permissions": {}}\n'


def test_exercise_restore_changes_nothing_outside_practice(repo: Path) -> None:
    write(repo / "practice/app/core.py", "edited\n")
    write(repo / "README.md", "an uncommitted edit outside practice\n")
    write(repo / "src/untracked.py", "x = 1\n")
    git(repo, "add", "README.md")  # a staged change: the index must survive too
    before = files_under(repo, skip="practice")

    restore(repo, NAME)

    assert files_under(repo, skip="practice") == before


def test_exercise_restore_never_reads_or_writes_evals(repo: Path) -> None:
    evals = repo / "evals"
    before = files_under(evals)
    # In this process, an audit hook records any file operation on evals/. In
    # subprocesses (git), taking away the folder's permissions makes a read fail.
    os.chmod(evals, 0)
    try:
        with watching(evals) as touched:
            restore(repo, NAME)
    finally:
        os.chmod(evals, 0o755)

    assert touched == []
    assert files_under(evals) == before
    assert practice_without_kept_dirs(repo) == starting_state(repo)


def test_exercise_unknown_name_fails_and_lists_the_exercises(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write(repo / "practice/exercises/02-other/start", git(repo, "rev-parse", "HEAD") + "\n")
    before = files_under(repo)

    code = main(["--root", str(repo), "nope"])

    out = capsys.readouterr().out
    assert code != 0
    assert "unknown exercise 'nope'" in out
    assert "01-fixture" in out and "02-other" in out
    assert files_under(repo) == before


def test_exercise_names_cannot_escape_the_exercises_folder(repo: Path) -> None:
    with pytest.raises(ExerciseError, match="unknown exercise"):
        restore(repo, "../../evals")


def test_exercise_with_a_missing_start_commit_fails_clearly(repo: Path) -> None:
    write(repo / f"practice/exercises/{NAME}/start", "0" * 40 + "\n")
    write(repo / "practice/app/core.py", "the human's edit\n")

    with pytest.raises(ExerciseError, match="not in this clone"):
        restore(repo, NAME)
    assert (repo / "practice/app/core.py").read_text() == "the human's edit\n"


def test_exercise_list_is_empty_without_an_exercises_folder(tmp_path: Path) -> None:
    assert list_exercises(tmp_path) == []


def test_exercise_cli_restores_and_reports(repo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    write(repo / "practice/app/core.py", "edited\n")

    assert main(["--root", str(repo), NAME]) == 0

    assert "restored practice/ to 01-fixture" in capsys.readouterr().out
    assert practice_without_kept_dirs(repo) == starting_state(repo)
