"""Put practice/ back at an exercise's starting state: `make exercise NAME=<nn-slug>`.

An exercise is a folder `practice/exercises/<nn-slug>/` holding the brief the
human reads and a one-line file `start` naming the commit whose `practice/`
tree is the starting state. Its answer key lives under `evals/datasets/practice/`,
and this module never goes there.

Why a commit and not a stored copy of the app: a copy inside practice/ would sit
next to the live code, so a Claude Code session doing the exercise could grep,
read or edit the wrong one. A commit keeps one copy of the code on disk, costs
nothing to store, and stays reachable because history on `main` is never
rewritten. The price is that restoring needs git, and a clone that lacks the
commit (a shallow one) can't restore; that case fails with a clear error.

A restore throws away everything else in practice/: edits, new files, ignored
files such as databases. Only `practice/exercises/` (the briefs) and
`practice/.claude/` (the guardrails that keep sessions out of the answer keys)
are kept as they are, because they belong to the lab, not to the exercise.
"""

import argparse
import io
import re
import shutil
import subprocess
import tarfile
import tempfile
from pathlib import Path

PRACTICE = "practice"
EXERCISES = "exercises"
KEPT = (EXERCISES, ".claude")
NAME_PATTERN = re.compile(r"\d{2}-[a-z0-9]+(?:-[a-z0-9]+)*")


class ExerciseError(Exception):
    """A restore that can't go ahead; practice/ is left as it was."""


def list_exercises(root: Path) -> list[str]:
    """Names of the exercises that have a `start` file, in order."""
    folder = root / PRACTICE / EXERCISES
    if not folder.is_dir():
        return []
    return sorted(
        path.name
        for path in folder.iterdir()
        if NAME_PATTERN.fullmatch(path.name) and (path / "start").is_file()
    )


def _start_commit(root: Path, name: str) -> str:
    known = list_exercises(root)
    if name not in known:
        listed = ", ".join(known) if known else "none yet"
        raise ExerciseError(f"unknown exercise {name!r}. Exercises: {listed}")
    commit = (root / PRACTICE / EXERCISES / name / "start").read_text().strip()
    if not re.fullmatch(r"[0-9a-f]{7,40}", commit):
        raise ExerciseError(f"{name}/start should hold a commit hash, not {commit!r}")
    return commit


def _git(root: Path, *args: str) -> bytes:
    result = subprocess.run(["git", "-C", str(root), *args], capture_output=True, check=False)
    if result.returncode != 0:
        raise ExerciseError(f"git {args[0]} failed: {result.stderr.decode().strip()}")
    return result.stdout


def _extract_practice(root: Path, commit: str, into: Path) -> Path:
    """Write the commit's practice/ tree into a scratch folder, reading only git objects."""
    try:
        _git(root, "cat-file", "-e", f"{commit}^{{commit}}")
    except ExerciseError:
        raise ExerciseError(f"commit {commit} is not in this clone (a shallow clone?)") from None
    archive = _git(root, "archive", "--format=tar", commit, "--", PRACTICE)
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        tar.extractall(into, filter="data")
    return into / PRACTICE


def _clear(practice: Path) -> None:
    for entry in practice.iterdir():
        if entry.name in KEPT:
            continue
        if entry.is_dir() and not entry.is_symlink():
            shutil.rmtree(entry)
        else:
            entry.unlink()


def restore(root: Path, name: str) -> str:
    """Make practice/ (minus the kept folders) byte-identical to the exercise's start commit.

    Everything is checked and extracted before practice/ is touched, so an error
    leaves the human's work in place. Returns the commit restored from.
    """
    commit = _start_commit(root, name)
    practice = root / PRACTICE
    with tempfile.TemporaryDirectory() as scratch:
        source = _extract_practice(root, commit, Path(scratch))
        _clear(practice)
        for entry in source.iterdir():
            if entry.name in KEPT:
                continue
            target = practice / entry.name
            if entry.is_dir() and not entry.is_symlink():
                shutil.copytree(entry, target, symlinks=True)
            else:
                shutil.copy2(entry, target, follow_symlinks=False)
    return commit


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Restore practice/ to an exercise's start.")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("name", nargs="?", default="", help="an exercise, like 01-vague-bug")
    args = parser.parse_args(argv)
    try:
        commit = restore(args.root, args.name)
    except ExerciseError as error:
        print(f"exercise: {error}")
        return 1
    print(f"exercise: restored practice/ to {args.name} (commit {commit[:12]})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
