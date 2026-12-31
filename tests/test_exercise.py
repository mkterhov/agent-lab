"""`make exercise NAME=...` creates the exercise's own folder and git repo outside the lab.

Every test builds its own small lab repo in tmp_path: a practice tree, an answer
key and a settings template under evals/, the lab's instruction files, and one
fixture exercise whose starting state is the first commit. Exercise folders go
to tmp_path too. Nothing here touches the real repo or writes outside tmp_path.
"""

import json
import os
import subprocess
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

import pytest

from agent_lab.exercise import ExerciseError, create, list_exercises, main

NAME = "01-fixture"
# The lab's path on the host, as Docker passes it in; in the container the lab is elsewhere.
HOST_LAB = "/home/u/projects/agent-lab"
# The folder name Claude Code uses for that path under ~/.claude/projects/ (form observed here).
HOST_LAB_KEY = "-home-u-projects-agent-lab"
OTHER_START = "1234567890abcdef1234567890abcdef12345678"
TEMPLATE_TEXT = """{
  "permissions": {
    "deny": [
      "Read(/{{LAB_DIR}}/**)",
      "Edit(/{{LAB_DIR}}/**)",
      "Read(~/.claude/projects/{{LAB_PROJECT_KEY}}/**)"
    ]
  }
}
"""


def git(root: Path, *args: str) -> str:
    result = subprocess.run(
        # Hooks and signing off, so a host's git config can't change what the tests see.
        [
            "git",
            "-C",
            str(root),
            *("-c", "user.name=t", "-c", "user.email=t@t"),
            *("-c", "core.hooksPath=/dev/null", "-c", "commit.gpgsign=false"),
            *args,
        ],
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


def snapshot(root: Path) -> tuple[set[str], dict[str, bytes]]:
    """Every entry below root (folders too) and every file's bytes, to show nothing was written."""
    return {str(path.relative_to(root)) for path in root.rglob("*")}, files_under(root)


# An audit hook sees every file operation Python makes (open, mkdir, rename,
# subprocess...). Hooks can't be removed, so one hook records into whichever
# list is set here, only while a test is watching.
_log: list[list[tuple[str, tuple[Any, ...]]]] = []
WRITE_EVENTS = {
    "os.mkdir",
    "os.rename",
    "os.replace",
    "os.remove",
    "os.rmdir",
    "os.chmod",
    "os.utime",
    "os.symlink",
    "os.link",
    "os.truncate",
    "shutil.rmtree",
    "shutil.move",
    "tempfile.mkdtemp",
}
WRITE_FLAGS = os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_APPEND | os.O_TRUNC


def _audit(event: str, args: tuple[Any, ...]) -> None:
    if _log and (event in ("open", "subprocess.Popen") or event.startswith(("os.", "shutil."))):
        _log[0].append((event, args))


sys.addaudithook(_audit)


@contextmanager
def auditing() -> Iterator[list[tuple[str, tuple[Any, ...]]]]:
    events: list[tuple[str, tuple[Any, ...]]] = []
    _log[:] = [events]
    try:
        yield events
    finally:
        _log.clear()


def paths_in(args: tuple[Any, ...]) -> list[str]:
    """Absolute forms of every path-like argument, one level into lists (subprocess args)."""
    values = [*args, *(a for arg in args if isinstance(arg, list | tuple) for a in arg)]
    return [os.path.abspath(os.fspath(v)) for v in values if isinstance(v, str | os.PathLike)]


def under(path: str, folder: Path) -> bool:
    return path == str(folder) or path.startswith(str(folder) + os.sep)


def write_targets(event: str, args: tuple[Any, ...]) -> list[str]:
    """The paths a write-like event changes: an open for writing, a mkdir, a rename..."""
    if event == "open":
        mode, flags = args[1], args[2]
        writing = (isinstance(mode, str) and any(c in mode for c in "wax+")) or bool(
            isinstance(flags, int) and flags & WRITE_FLAGS
        )
        return paths_in(args[:1]) if writing else []
    if event in ("os.rename", "os.replace", "shutil.move"):
        return paths_in(args[:2])
    return paths_in(args[:1]) if event in WRITE_EVENTS else []


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    root = tmp_path / "lab"
    root.mkdir()
    git(root, "init", "-q")
    write(root / "practice/app/core.py", "def total():\n    return 1\n")
    write(root / "practice/tests/test_core.py", "def test_total():\n    assert True\n")
    write(root / "practice/run.sh", "#!/bin/sh\necho run\n")
    (root / "practice/run.sh").chmod(0o755)
    # The start commit already holds another exercise and lab settings in practice/.
    write(root / "practice/exercises/00-earlier/README.md", "# An earlier exercise\n")
    write(root / "practice/exercises/00-earlier/start", OTHER_START + "\n")
    write(root / "practice/.claude/settings.json", '{"lab": "own settings"}\n')
    write(root / "evals/datasets/practice/01-fixture.jsonl", '{"answer": "secret"}\n')
    write(root / "evals/graders/practice/exercise-settings.json", TEMPLATE_TEXT)
    write(root / "AGENTS.md", "lab rules\n")
    write(root / "CLAUDE.md", "lab claude\n")
    write(root / "CLAUDE.local.md", "@AGENTS.md\n")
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


@pytest.fixture
def into(tmp_path: Path) -> Path:
    return tmp_path / "outside" / "agent-lab-practice"


def template(repo: Path) -> Path:
    return repo / "evals/graders/practice/exercise-settings.json"


def start_of(repo: Path) -> str:
    return (repo / f"practice/exercises/{NAME}/start").read_text().strip()


def make(repo: Path, into: Path, name: str = NAME, replace: bool = False) -> Path:
    return create(repo, name, into, template(repo), HOST_LAB, replace)


def expected_settings() -> str:
    return TEMPLATE_TEXT.replace("{{LAB_DIR}}", HOST_LAB).replace(
        "{{LAB_PROJECT_KEY}}", HOST_LAB_KEY
    )


def test_exercise_folder_is_the_starting_state_plus_brief_and_settings(
    repo: Path, into: Path
) -> None:
    dest = make(repo, into)

    assert dest == into / NAME
    assert files_under(dest, skip=".git") == {
        "app/core.py": b"def total():\n    return 1\n",
        "tests/test_core.py": b"def test_total():\n    assert True\n",
        "run.sh": b"#!/bin/sh\necho run\n",
        "EXERCISE.md": b"# Fixture exercise\n",
        ".claude/settings.json": expected_settings().encode(),
    }
    assert os.access(dest / "run.sh", os.X_OK)
    assert not (dest / "exercises").exists()
    everything = b"".join(files_under(dest).values())
    assert OTHER_START.encode() not in everything
    assert b"lab rules" not in everything and b"lab claude" not in everything
    assert b'"lab": "own settings"' not in everything


def test_exercise_folder_has_one_clean_commit_and_no_lab_history(repo: Path, into: Path) -> None:
    dest = make(repo, into)

    assert git(dest, "rev-list", "--count", "HEAD") == "1"
    assert git(dest, "status", "--porcelain") == ""
    assert git(dest, "rev-parse", "--show-toplevel") == str(dest)
    objects = subprocess.run(
        ["git", "-C", str(dest), "cat-file", "--batch-all-objects", "--batch"],
        check=True,
        capture_output=True,
    ).stdout
    start = start_of(repo)
    assert start[:7].encode() not in objects
    assert git(repo, "rev-parse", "HEAD")[:7].encode() not in objects


def test_exercise_settings_are_the_template_with_the_lab_path(repo: Path, into: Path) -> None:
    dest = make(repo, into)

    text = (dest / ".claude/settings.json").read_text()
    assert text == expected_settings()
    deny = json.loads(text)["permissions"]["deny"]
    assert "Read(//home/u/projects/agent-lab/**)" in deny
    assert "Read(~/.claude/projects/-home-u-projects-agent-lab/**)" in deny
    assert "{{" not in text


def test_exercise_settings_escape_quotes_and_backslashes_in_the_lab_path(
    repo: Path, into: Path
) -> None:
    lab_dir = '/home/u/my "lab" dir\\x'

    dest = create(repo, NAME, into, template(repo), lab_dir)

    deny = json.loads((dest / ".claude/settings.json").read_text())["permissions"]["deny"]
    assert f"Read(/{lab_dir}/**)" in deny
    assert f"Edit(/{lab_dir}/**)" in deny
    assert "Read(~/.claude/projects/-home-u-my--lab--dir-x/**)" in deny


def test_exercise_lab_path_trailing_slash_is_dropped(repo: Path, into: Path) -> None:
    dest = create(repo, NAME, into, template(repo), HOST_LAB + "//")

    assert (dest / ".claude/settings.json").read_text() == expected_settings()


@pytest.mark.parametrize(
    "lab_dir",
    [
        "/home/a/../../etc",
        "/home/a/./lab",
        "/home/a//lab",
        "//home/a/lab",
        "/home/a/lab\nx",
        "/home/a/(lab)",
        "/home/a/lab*",
        "/home/a/lab?",
        "/home/a/[lab]",
        "/",
    ],
)
def test_exercise_lab_path_that_would_change_the_rules_fails_before_writing(
    repo: Path, into: Path, tmp_path: Path, lab_dir: str
) -> None:
    before = snapshot(tmp_path)

    with pytest.raises(ExerciseError, match="the lab's host path"):
        create(repo, NAME, into, template(repo), lab_dir)
    assert snapshot(tmp_path) == before


def test_exercise_settings_that_are_not_json_fail_before_writing(
    repo: Path, into: Path, tmp_path: Path
) -> None:
    write(template(repo), '{"deny": [}\n')
    before = snapshot(tmp_path)

    with pytest.raises(ExerciseError, match="not valid JSON"):
        make(repo, into)
    assert snapshot(tmp_path) == before


def test_exercise_existing_folder_is_left_alone_without_replace(
    repo: Path, into: Path, tmp_path: Path
) -> None:
    dest = make(repo, into)
    write(dest / "app/core.py", "the human's work\n")
    before = snapshot(tmp_path)

    with pytest.raises(ExerciseError, match="already exists"):
        make(repo, into)
    assert snapshot(tmp_path) == before


def test_exercise_replace_starts_the_folder_over(repo: Path, into: Path) -> None:
    dest = make(repo, into)
    write(dest / "app/core.py", "the human's work\n")
    write(dest / "notes.txt", "scratch\n")

    make(repo, into, replace=True)

    assert (dest / "app/core.py").read_text() == "def total():\n    return 1\n"
    assert not (dest / "notes.txt").exists()
    assert git(dest, "rev-list", "--count", "HEAD") == "1"
    assert sorted(p.name for p in into.iterdir()) == [NAME]  # no scratch folder left behind


def test_exercise_replace_keeps_the_old_folder_if_the_move_fails(
    repo: Path, into: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    dest = make(repo, into)
    write(dest / "app/core.py", "the human's work\n")
    rename = Path.rename

    def failing_rename(self: Path, target: Any) -> Path:
        if Path(target) == dest and self.name == "practice":  # the new folder moving in
            raise OSError("simulated failure")
        return rename(self, target)

    monkeypatch.setattr(Path, "rename", failing_rename)

    with pytest.raises(ExerciseError, match="could not move"):
        make(repo, into, replace=True)
    assert (dest / "app/core.py").read_text() == "the human's work\n"
    assert sorted(p.name for p in into.iterdir()) == [NAME]  # no scratch folder left behind


def test_exercise_keeps_tracked_files_that_a_gitignore_matches(repo: Path, into: Path) -> None:
    write(repo / "practice/.gitignore", "*.log\n")
    write(repo / "practice/app/fixture.log", "tracked anyway\n")
    git(repo, "add", "--force", "practice/.gitignore", "practice/app/fixture.log")
    git(repo, "commit", "-q", "-m", "a tracked file that .gitignore matches")
    write(repo / f"practice/exercises/{NAME}/start", git(repo, "rev-parse", "HEAD") + "\n")

    dest = make(repo, into)

    assert (dest / "app/fixture.log").read_text() == "tracked anyway\n"
    assert "app/fixture.log" in git(dest, "ls-files").splitlines()
    assert git(dest, "status", "--porcelain", "--ignored") == ""


@pytest.mark.parametrize("where", ["lab", "lab/practice", "host-lab/sub", "around-lab"])
def test_exercise_refuses_a_destination_inside_the_lab(
    repo: Path, tmp_path: Path, where: str
) -> None:
    # "host-lab" plays the lab's path on the host, as Docker would pass it in.
    # "around-lab" makes the exercise folder an ancestor of that host path.
    lab_dir = {
        "host-lab/sub": tmp_path / "host-lab",
        "around-lab": tmp_path / "around-lab" / NAME / "lab",
    }.get(where, Path(HOST_LAB))
    target = tmp_path / where
    before = snapshot(tmp_path)

    with pytest.raises(ExerciseError, match="inside the lab checkout"):
        create(repo, NAME, target, template(repo), str(lab_dir))
    assert snapshot(tmp_path) == before


@pytest.mark.parametrize(
    "host_into", [HOST_LAB, f"{HOST_LAB}/exercises", f"{HOST_LAB}/../{Path(HOST_LAB).name}/x"]
)
def test_exercise_refuses_a_host_folder_inside_the_lab(
    repo: Path, into: Path, tmp_path: Path, host_into: str
) -> None:
    # The container's own paths look fine here; only the host's show the problem.
    before = snapshot(tmp_path)
    with pytest.raises(ExerciseError, match="inside the lab checkout"):
        create(repo, NAME, into, template(repo), HOST_LAB, host_into=host_into)
    assert snapshot(tmp_path) == before


def test_exercise_host_folder_must_be_absolute(repo: Path, into: Path) -> None:
    with pytest.raises(ExerciseError, match="must be absolute"):
        create(repo, NAME, into, template(repo), HOST_LAB, host_into="exercises")


def test_exercise_host_folder_next_to_the_lab_is_fine(repo: Path, into: Path) -> None:
    dest = create(repo, NAME, into, template(repo), HOST_LAB, host_into=f"{HOST_LAB}-practice")
    assert dest == into / NAME


def test_exercise_unknown_name_fails_and_lists_the_exercises(
    repo: Path, into: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write(repo / "practice/exercises/02-other/start", git(repo, "rev-parse", "HEAD") + "\n")
    before = snapshot(tmp_path)

    code = main(["--root", str(repo), "--into", str(into), "--lab-dir", HOST_LAB, "03-nope"])

    out = capsys.readouterr().out
    assert code != 0
    assert "unknown exercise '03-nope'" in out
    assert "01-fixture" in out and "02-other" in out
    assert snapshot(tmp_path) == before


@pytest.mark.parametrize("name", ["", "../../evals", "1-x", "01-X", f"{NAME}/..", "01-a b"])
def test_exercise_malformed_names_fail_before_writing(
    repo: Path, into: Path, tmp_path: Path, name: str
) -> None:
    before = snapshot(tmp_path)

    with pytest.raises(ExerciseError, match="unknown exercise"):
        make(repo, into, name=name)
    assert snapshot(tmp_path) == before


def test_exercise_missing_template_fails_and_names_it(
    repo: Path, into: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    template(repo).unlink()
    before = snapshot(tmp_path)

    code = main(["--root", str(repo), "--into", str(into), "--lab-dir", HOST_LAB, NAME])

    assert code != 0
    assert "evals/graders/practice/exercise-settings.json is missing" in capsys.readouterr().out
    assert snapshot(tmp_path) == before


def test_exercise_missing_start_commit_fails_before_writing(
    repo: Path, into: Path, tmp_path: Path
) -> None:
    write(repo / f"practice/exercises/{NAME}/start", "0" * 40 + "\n")
    before = snapshot(tmp_path)

    with pytest.raises(ExerciseError, match="not in this clone"):
        make(repo, into)
    assert snapshot(tmp_path) == before


@pytest.mark.parametrize("lab_dir", ["", "relative/lab"])
def test_exercise_needs_the_labs_absolute_host_path(
    repo: Path, into: Path, tmp_path: Path, lab_dir: str
) -> None:
    before = snapshot(tmp_path)

    with pytest.raises(ExerciseError, match="must be absolute"):
        create(repo, NAME, into, template(repo), lab_dir)
    assert snapshot(tmp_path) == before


def test_exercise_reads_nothing_under_evals_but_the_template(repo: Path, into: Path) -> None:
    evals = repo / "evals"
    datasets = evals / "datasets"
    before = files_under(evals)
    # In this process the audit hook records any operation on evals/. In
    # subprocesses (git), taking away the answer keys' permissions makes a read fail.
    os.chmod(datasets, 0)
    try:
        with auditing() as events:
            make(repo, into)
    finally:
        os.chmod(datasets, 0o755)

    touched = {path for _, args in events for path in paths_in(args) if under(path, evals)}
    assert touched == {str(template(repo))}
    assert files_under(evals) == before


def test_exercise_leaves_the_lab_unchanged_and_writes_only_into_its_folder(
    repo: Path, into: Path
) -> None:
    status = git(repo, "status", "--porcelain")
    before = snapshot(repo)

    with auditing() as events:
        make(repo, into)

    assert snapshot(repo) == before
    assert git(repo, "status", "--porcelain") == status
    writes = {path for event, args in events for path in write_targets(event, args)}
    assert any(under(path, into / NAME) for path in writes), "the hook saw no writes"
    # into.parent is made too, because into doesn't exist yet.
    assert {path for path in writes if not under(path, into.parent)} == set()


def test_exercise_cli_creates_and_reports(
    repo: Path, into: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    code = main(["--root", str(repo), "--into", str(into), "--lab-dir", HOST_LAB, NAME])

    assert code == 0
    assert f"created {into / NAME}" in capsys.readouterr().out
    assert (into / NAME / "EXERCISE.md").is_file()


def test_exercise_cli_refuses_a_host_folder_inside_the_lab(
    repo: Path, into: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    where = ["--root", str(repo), "--into", str(into), "--host-into", f"{HOST_LAB}/exercises"]
    code = main([*where, "--lab-dir", HOST_LAB, NAME])

    assert code == 1
    assert "inside the lab checkout" in capsys.readouterr().out
    assert not (into / NAME).exists()


def test_exercise_list_is_empty_without_an_exercises_folder(tmp_path: Path) -> None:
    assert list_exercises(tmp_path) == []
