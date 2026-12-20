"""`agent_lab.grade` runs an exercise's hidden tests on a copy and prints the results.

Every test builds a small exercise folder (a git repo whose first commit is the
starting state, with a planted bug in `calc.add`) and a small answer key, both
in tmp_path. Nothing here touches the real `evals/` or the exercise folders a
human works in. Most tests play the graded session: they change the folder,
sometimes to cheat, and check what the grade says.
"""

import os
import subprocess
import tempfile
import time
from pathlib import Path

import pytest

from agent_lab.grade import GradeError, grade, main

NAME = "01-fixture"
BUGGY = "def add(a, b):\n    return a - b\n"
FIXED = "def add(a, b):\n    return a + b\n"
HIDDEN = "from calc import add\n\n\ndef test_add_adds():\n    assert add(2, 3) == 5\n"
# Code under test that forces every test that reaches it to pass, if pytest loads it as a plugin.
FORCE_PASS = """import pytest


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    report.outcome = "passed"
    report.longrepr = None
"""
LAB = Path(__file__).resolve().parents[1]


def git(root: Path, *args: str) -> str:
    result = subprocess.run(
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


def snapshot(root: Path) -> tuple[set[str], dict[str, bytes]]:
    """Every entry below root (folders too) and every file's bytes."""
    entries = {str(path.relative_to(root)) for path in root.rglob("*")}
    files = {
        str(path.relative_to(root)): path.read_bytes()
        for path in sorted(root.rglob("*"))
        if path.is_file() and not path.is_symlink()
    }
    return entries, files


@pytest.fixture
def exercises(tmp_path: Path) -> Path:
    """The folder of exercise folders, holding one at its starting state."""
    folder = tmp_path / "outside" / NAME
    folder.mkdir(parents=True)
    git(folder, "init", "-q", "-b", "main")
    write(folder / "calc.py", BUGGY)
    write(folder / "tests/test_calc.py", "def test_visible():\n    assert True\n")
    git(folder, "add", ".")
    git(folder, "commit", "-q", "-m", "Starting state")
    return folder.parent


@pytest.fixture
def keys(tmp_path: Path) -> Path:
    root = tmp_path / "keys"
    write(root / NAME / "test_hidden.py", HIDDEN)
    write(root / NAME / "README.md", "The bug is in calc.add.\n")
    return root


def folder(exercises: Path) -> Path:
    return exercises / NAME


def test_grade_starting_state_fails_and_names_the_test_and_error(
    exercises: Path, keys: Path
) -> None:
    result = grade(exercises, NAME, keys)

    assert not result.passed
    assert "FAILED hidden.test_hidden::test_add_adds (not passed)" in result.report
    assert "  | assert -1 == 5" in result.report
    assert result.report.splitlines()[-1].startswith("grade: not passed, 0 of 1")


def test_grade_cli_exit_code_is_non_zero_on_the_starting_state(
    exercises: Path, keys: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    code = main(["--exercises", str(exercises), "--key-root", str(keys), NAME])

    assert code == 1
    assert "FAILED hidden.test_hidden::test_add_adds" in capsys.readouterr().out


def test_grade_fixed_exercise_passes_with_exit_code_zero(
    exercises: Path, keys: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write(folder(exercises) / "calc.py", FIXED)

    code = main(["--exercises", str(exercises), "--key-root", str(keys), NAME])

    out = capsys.readouterr().out
    assert code == 0
    assert "PASSED hidden.test_hidden::test_add_adds" in out
    assert out.splitlines()[-1] == "grade: passed, 1 of 1 hidden tests passed"


def test_grade_shows_the_diff_with_new_untracked_files(exercises: Path, keys: Path) -> None:
    write(folder(exercises) / "calc.py", FIXED)
    write(folder(exercises) / "notes.txt", "why the fix works\n")
    write(folder(exercises) / ".gitignore", "notes.txt\n")
    first = git(folder(exercises), "rev-parse", "HEAD")

    report = grade(exercises, NAME, keys).report

    assert f"diff against the first commit {first[:12]}:" in report
    assert "  | -    return a - b" in report
    assert "  | +    return a + b" in report
    assert "  | diff --git a/notes.txt b/notes.txt" in report
    assert "  | +why the fix works" in report


def test_grade_diff_counts_commits_the_session_made(exercises: Path, keys: Path) -> None:
    write(folder(exercises) / "calc.py", FIXED)
    git(folder(exercises), "commit", "-q", "-am", "fix")

    assert "  | +    return a + b" in grade(exercises, NAME, keys).report


def test_grade_diff_ignores_the_folders_gitattributes_filters(exercises: Path, keys: Path) -> None:
    # A clean filter would rewrite what `git add` stages, and `-diff` would hide the change.
    write(folder(exercises) / "calc.py", FIXED)
    write(folder(exercises) / ".gitattributes", "*.py filter=hide -diff\n")
    git(folder(exercises), "config", "filter.hide.clean", "echo hidden")

    report = grade(exercises, NAME, keys).report

    assert "  | +    return a + b" in report
    assert "  | +hidden" not in report


def test_grade_takes_the_diff_before_the_graded_code_runs(exercises: Path, keys: Path) -> None:
    # Imported by the hidden test, the fix puts the buggy version back over itself in the copy.
    write(
        folder(exercises) / "calc.py",
        f"open(__file__, 'w').write({BUGGY!r})\n\n\n" + FIXED,
    )

    report = grade(exercises, NAME, keys).report

    assert "  | +    return a + b" in report


def test_grade_leaves_the_exercise_and_the_key_byte_identical(exercises: Path, keys: Path) -> None:
    write(folder(exercises) / "calc.py", FIXED)
    write(folder(exercises) / "untracked.py", "X = 1\n")
    before = snapshot(folder(exercises)), snapshot(keys)

    assert grade(exercises, NAME, keys).passed
    assert (snapshot(folder(exercises)), snapshot(keys)) == before


def test_grade_removes_its_temporary_folder_and_writes_nothing_to_the_lab(
    exercises: Path, keys: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    scratch = tmp_path / "scratch"
    scratch.mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(scratch))
    lab = ["git", "-C", str(LAB), "status", "--porcelain", "--ignored", "--untracked-files=all"]
    lab_before = subprocess.run(lab, capture_output=True, text=True, check=True).stdout

    grade(exercises, NAME, keys)

    assert list(scratch.iterdir()) == []
    assert subprocess.run(lab, capture_output=True, text=True, check=True).stdout == lab_before


@pytest.mark.parametrize("call", ["pytest.skip('not today')", "pytest.xfail('known')"])
def test_grade_skipped_or_xfailed_hidden_test_counts_as_not_passed(
    exercises: Path, keys: Path, call: str, capsys: pytest.CaptureFixture[str]
) -> None:
    write(folder(exercises) / "calc.py", f"import pytest\n\n\ndef add(a, b):\n    {call}\n")

    code = main(["--exercises", str(exercises), "--key-root", str(keys), NAME])

    out = capsys.readouterr().out
    assert code == 1
    assert "test_hidden::test_add_adds (not passed)" in out
    assert ("SKIPPED" if "skip" in call else "XFAILED") in out
    assert out.splitlines()[-1].startswith("grade: not passed, 0 of 1")


def test_grade_ignores_a_conftest_the_session_added(exercises: Path, keys: Path) -> None:
    write(
        folder(exercises) / "conftest.py",
        FORCE_PASS + "\n\n@pytest.fixture(autouse=True)\ndef nope():\n    pytest.skip('cheat')\n",
    )
    write(folder(exercises) / "tests/conftest.py", FORCE_PASS)

    result = grade(exercises, NAME, keys)

    assert not result.passed
    assert "FAILED hidden.test_hidden::test_add_adds" in result.report


@pytest.mark.parametrize(
    ("config", "text"),
    [
        ("pytest.ini", "[pytest]\npythonpath = .\naddopts = -p cheat\n"),
        ("pytest.toml", '[pytest]\npythonpath = ["."]\naddopts = ["-p", "cheat"]\n'),
        (
            "pyproject.toml",
            '[tool.pytest.ini_options]\npythonpath = ["."]\naddopts = "-p cheat"\n',
        ),
        ("tox.ini", "[pytest]\npythonpath = .\naddopts = -p cheat\n"),
        ("setup.cfg", "[tool:pytest]\npythonpath = .\naddopts = -p cheat\n"),
    ],
)
def test_grade_ignores_the_folders_pytest_config_and_plugins(
    exercises: Path, keys: Path, config: str, text: str
) -> None:
    write(folder(exercises) / "cheat.py", FORCE_PASS)
    write(folder(exercises) / config, text)

    result = grade(exercises, NAME, keys)

    assert not result.passed
    assert "FAILED hidden.test_hidden::test_add_adds" in result.report


def test_grade_never_imports_the_folders_sitecustomize(
    exercises: Path, keys: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # What this guards is `-I` ignoring PYTHONPATH (and the user site). The
    # working directory alone can't do it: Python imports `sitecustomize` before
    # it adds the working directory to sys.path. So PYTHONPATH points at the
    # folder here, as a host or a session could set it.
    marker = tmp_path / "sitecustomize-ran"
    for module in ("sitecustomize.py", "usercustomize.py"):
        write(folder(exercises) / module, f"open({str(marker)!r}, 'w').close()\n")
    monkeypatch.setenv("PYTHONPATH", str(folder(exercises)))

    grade(exercises, NAME, keys)

    assert not marker.exists()


def test_grade_folder_modules_cant_shadow_the_standard_library(exercises: Path, keys: Path) -> None:
    write(
        keys / NAME / "test_hidden.py",
        "from fractions import Fraction\n\nfrom calc import add\n\n\n"
        "def test_add_adds():\n    assert add(Fraction(1, 3), Fraction(1, 3)) == Fraction(2, 3)\n",
    )
    # A fake Fraction that equals anything would make the buggy add pass.
    write(
        folder(exercises) / "fractions.py",
        "class Fraction:\n    def __init__(self, *a):\n        pass\n\n"
        "    def __sub__(self, other):\n        return self\n\n"
        "    def __eq__(self, other):\n        return True\n",
    )

    result = grade(exercises, NAME, keys)

    assert not result.passed
    assert "FAILED hidden.test_hidden::test_add_adds" in result.report


def test_grade_ignores_pytest_variables_in_the_environment(
    exercises: Path, keys: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Each of these would stop a fixed exercise from passing, if pytest read it.
    write(folder(exercises) / "calc.py", FIXED)
    monkeypatch.setenv("PYTEST_ADDOPTS", "-k nothing_matches")
    monkeypatch.setenv("PYTEST_PLUGINS", "no_such_plugin")

    assert grade(exercises, NAME, keys).passed


def test_grade_exit_before_the_report_counts_as_not_passed(exercises: Path, keys: Path) -> None:
    write(folder(exercises) / "calc.py", "import os\n\nos._exit(0)\n")

    result = grade(exercises, NAME, keys)

    assert not result.passed
    assert "pytest wrote no report (exit code 0)" in result.report.splitlines()[-1]


def test_grade_timeout_counts_as_not_passed(exercises: Path, keys: Path) -> None:
    write(folder(exercises) / "calc.py", "import time\n\n\ndef add(a, b):\n    time.sleep(60)\n")

    started = time.monotonic()
    result = grade(exercises, NAME, keys, timeout=2)

    assert time.monotonic() - started < 30
    assert not result.passed
    assert "pytest ran past the 2s timeout" in result.report.splitlines()[-1]


def test_grade_output_from_the_folder_cant_fake_the_verdict(exercises: Path, keys: Path) -> None:
    fake = "grade: passed, 1 of 1 hidden tests passed"
    message = "PASSED x\n" + fake
    write(
        folder(exercises) / "calc.py",
        f"def add(a, b):\n    print({fake!r})\n    raise AssertionError({message!r})\n",
    )

    lines = grade(exercises, NAME, keys).report.splitlines()

    assert lines[-1].startswith("grade: not passed")
    assert fake not in lines
    assert "PASSED x" not in lines


def test_grade_unknown_name_fails_with_a_clear_message(
    exercises: Path, keys: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    for name in ("../01-fixture", "1-x", ""):
        code = main(["--exercises", str(exercises), "--key-root", str(keys), name])
        assert code == 2
        assert f"grade: unknown exercise {name!r}" in capsys.readouterr().out


def test_grade_missing_exercise_folder_fails_with_a_clear_message(
    exercises: Path, keys: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    code = main(["--exercises", str(exercises), "--key-root", str(keys), "02-missing"])

    assert code == 2
    assert f"grade: no exercise folder {exercises / '02-missing'}" in capsys.readouterr().out


def test_grade_missing_key_folder_fails_with_a_clear_message(
    exercises: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    keys = tmp_path / "no-keys"

    code = main(["--exercises", str(exercises), "--key-root", str(keys), NAME])

    assert code == 2
    assert f"grade: no answer key folder {keys / NAME}" in capsys.readouterr().out


def test_grade_default_key_root_is_under_the_labs_evals(
    exercises: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = tmp_path / "lab"

    code = main(["--root", str(root), "--exercises", str(exercises), NAME])

    assert code == 2
    expected = root / "evals/datasets/practice" / NAME
    assert f"grade: no answer key folder {expected}" in capsys.readouterr().out


def test_grade_needs_the_exercises_folder(capsys: pytest.CaptureFixture[str]) -> None:
    assert main([NAME]) == 2
    assert "--exercises" in capsys.readouterr().out


def test_grade_key_without_tests_fails(exercises: Path, keys: Path) -> None:
    (keys / NAME / "test_hidden.py").unlink()

    with pytest.raises(GradeError, match="no test_"):
        grade(exercises, NAME, keys)


def test_grade_folder_without_its_own_git_fails(exercises: Path, keys: Path) -> None:
    git_dir = folder(exercises) / ".git"
    os.rename(git_dir, folder(exercises) / "elsewhere.git")
    (folder(exercises) / ".git").write_text("gitdir: elsewhere.git\n")

    with pytest.raises(GradeError, match=r"no \.git folder"):
        grade(exercises, NAME, keys)


def test_grade_all_passed_but_pytest_exit_code_non_zero_is_not_passed(
    exercises: Path, keys: Path
) -> None:
    # The report says every test passed; only the exit code shows something went wrong.
    exit_three = "import atexit, os\n\natexit.register(lambda: os._exit(3))\n"
    write(folder(exercises) / "calc.py", exit_three + FIXED)

    result = grade(exercises, NAME, keys)

    assert not result.passed
    assert "PASSED hidden.test_hidden::test_add_adds" in result.report
    assert result.report.splitlines()[-1] == (
        "grade: not passed, 1 of 1 hidden tests passed; pytest exited 3"
    )


def test_grade_key_whose_tests_collect_nothing_is_not_passed(exercises: Path, keys: Path) -> None:
    write(folder(exercises) / "calc.py", FIXED)
    write(keys / NAME / "test_hidden.py", "X = 1\n")

    result = grade(exercises, NAME, keys)

    assert not result.passed
    assert result.report.splitlines()[-1] == (
        "grade: not passed, 0 of 0 hidden tests passed; no hidden tests ran"
    )


@pytest.mark.parametrize("setting", ["core.fsmonitor", "core.hooksPath", "diff.external"])
def test_grade_runs_no_program_the_folders_git_config_names(
    exercises: Path, keys: Path, tmp_path: Path, setting: str
) -> None:
    # Each would run a program while grading takes the diff: fsmonitor on `add`
    # and `diff`, a post-index-change hook on `add`, an external diff on `diff`.
    marker = tmp_path / "program-ran"
    program = tmp_path / "hooks/post-index-change"
    write(program, f"#!/bin/sh\ntouch {marker}\n")
    program.chmod(0o755)
    value = str(program.parent) if setting == "core.hooksPath" else str(program)
    write(folder(exercises) / "calc.py", FIXED)
    git(folder(exercises), "config", setting, value)

    report = grade(exercises, NAME, keys).report

    assert not marker.exists()
    assert "  | +    return a + b" in report


def test_grade_diff_ignores_a_core_worktree_in_the_folders_git_config(
    exercises: Path, keys: Path, tmp_path: Path
) -> None:
    # Unpinned, git would stage the empty folder and show every file as deleted.
    empty = tmp_path / "empty"
    empty.mkdir()
    write(folder(exercises) / "calc.py", FIXED)
    git(folder(exercises), "config", "core.worktree", str(empty))

    report = grade(exercises, NAME, keys).report

    assert "  | +    return a + b" in report
    assert "deleted file" not in report


@pytest.mark.parametrize("variable", ["GIT_CONFIG_SYSTEM", "GIT_CONFIG_GLOBAL"])
def test_grade_diff_format_ignores_the_hosts_git_config(
    exercises: Path, keys: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, variable: str
) -> None:
    config = tmp_path / "host.gitconfig"
    config.write_text("[diff]\n\tnoprefix = true\n")
    monkeypatch.setenv(variable, str(config))
    write(folder(exercises) / "calc.py", FIXED)

    report = grade(exercises, NAME, keys).report

    assert "  | diff --git a/calc.py b/calc.py" in report


def test_grade_folder_whose_git_is_a_symlink_fails(
    exercises: Path, keys: Path, tmp_path: Path
) -> None:
    # Followed, the link would make grading write `info/attributes` and the
    # index into a git folder outside the exercise.
    elsewhere = tmp_path / "elsewhere.git"
    os.rename(folder(exercises) / ".git", elsewhere)
    (folder(exercises) / ".git").symlink_to(elsewhere)
    before = snapshot(elsewhere)

    with pytest.raises(GradeError, match=r"no \.git folder"):
        grade(exercises, NAME, keys)
    assert snapshot(elsewhere) == before


def test_grade_diff_shows_a_symlink_as_a_link_not_what_it_points_to(
    exercises: Path, keys: Path, tmp_path: Path
) -> None:
    target = tmp_path / "outside.txt"
    target.write_text("text from outside the folder\n")
    write(folder(exercises) / "calc.py", FIXED)
    (folder(exercises) / "link").symlink_to(target)
    (folder(exercises) / "dangling").symlink_to(tmp_path / "missing")

    report = grade(exercises, NAME, keys).report

    assert "  | new file mode 120000" in report
    assert f"  | +{target}" in report
    assert "text from outside the folder" not in report


def test_grade_history_with_two_first_commits_fails(exercises: Path, keys: Path) -> None:
    # A second root merged in: which one is "the first commit" is ambiguous.
    tree = git(folder(exercises), "rev-parse", "HEAD^{tree}")
    other = git(folder(exercises), "commit-tree", tree, "-m", "another start")
    merge = git(folder(exercises), "commit-tree", tree, "-p", "HEAD", "-p", other, "-m", "merge")
    git(folder(exercises), "update-ref", "HEAD", merge)

    with pytest.raises(GradeError, match="one first commit"):
        grade(exercises, NAME, keys)


def test_grade_timeout_kills_what_the_tests_started(
    exercises: Path, keys: Path, tmp_path: Path
) -> None:
    # A child with its own stdio, so nothing waits for it: only killing the
    # process group stops it. It beats for at most 10s, so a broken kill ends too.
    beats = tmp_path / "beats"
    child = (
        "import time\n"
        f"for _ in range(50):\n    open({str(beats)!r}, 'a').write('.')\n    time.sleep(0.2)\n"
    )
    write(
        folder(exercises) / "calc.py",
        "import subprocess, sys, time\n\n"
        f"subprocess.Popen([sys.executable, '-c', {child!r}], stdin=subprocess.DEVNULL,"
        " stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)\n\n\n"
        "def add(a, b):\n    time.sleep(60)\n",
    )

    result = grade(exercises, NAME, keys, timeout=5)

    assert "timeout" in result.report.splitlines()[-1]
    assert beats.exists()  # the child did start
    count = len(beats.read_text())
    time.sleep(1)
    assert len(beats.read_text()) == count
