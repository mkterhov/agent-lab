"""Grade a finished exercise with its hidden tests (`python -m agent_lab.grade`; a
`make grade` target comes in Task 3).

An exercise folder (made by `make exercise`) is a git repo whose first commit is
the starting state. Its answer key is a folder `<key-root>/<nn-slug>/` holding
the hidden tests (`test_*.py`, plus any helpers or `conftest.py` they need).
This module copies both to a temporary folder, runs the hidden tests against
the copy, and prints what the Evaluator judges from: every hidden test's
outcome, the failures with their errors, and the diff against the first commit.
It never writes to the exercise folder, the key or the lab.

Running the graded code is running untrusted code: the session that wrote it
could have put anything in it. The container is the boundary; this is not a
sandbox. What this module does is keep the folder from changing *how the tests
are run and counted*, which it controls when grading starts:

- the hidden tests sit outside the copied folder, with a pytest config and a
  `conftest.py` written here (`-c`, `--rootdir`, `--confcutdir`), so the
  folder's `conftest.py`, `pytest.ini`, `pyproject.toml`, `tox.ini`,
  `setup.cfg` and `-p` plugins are never loaded;
- Python runs isolated (`-I`), so neither `PYTHONPATH` nor the user site can
  put the folder on `sys.path` early enough for its `sitecustomize.py` to be
  imported (Python imports it before it adds the working directory), and
  `PYTEST_*` variables and plugin autoloading are switched off;
- the folder goes at the *end* of `sys.path`, so a module there can't shadow
  the standard library or an installed package that a hidden test imports;
- results come from a JUnit XML report written outside the copied folder, and a
  test passes only if the report says it passed *and* pytest exited 0. Skipped,
  xfailed, errored and missing results, a crash and a timeout are not passed;
- the diff is taken before any graded code runs, from a copy whose `.git` is a
  real folder (copied with its symlinks as links) with exactly one first
  commit, with git pinned to that copy, the system and global git config
  ignored, and the copy's hooks, fsmonitor, filters and external diff tools
  off. `--no-textconv` is belt and braces: the `!diff` attribute written into
  the copy already stops any diff driver, so no text conversion can be chosen;
- everything printed that the folder controls (pytest's output, failure text,
  the diff) is indented with `  | `, so it can't pass for this module's lines.
  The last line is always the verdict.

Not defended: code that runs during the tests can do what any Python can. It
can patch pytest from inside, find the report's path and write a fake one, then
exit before pytest does; read the key; exhaust memory or disk. The fake report
is not hypothetical: the Evaluator of Task 2 forged one and got a pass. The
defense, under this threat model, is that the forging code is in the diff,
which is taken before any graded code runs. So whoever reads a grade must read
the diff, not only the verdict line.

Also not defended: a session that rewrote its git history (amending the first
commit) or nested a git repo in its folder hides that part of the diff. Those
need a sandbox or the lab's own copy of the starting state, not a script.
"""

import argparse
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path

from agent_lab.exercise import GIT_QUIET, NAME_PATTERN

KEY_ROOT = Path("evals/datasets/practice")
TIMEOUT = 300.0  # seconds for the whole pytest run
UNTRUSTED = "  | "
# Applied to the copy only. `.git/info/attributes` beats the folder's own
# .gitattributes: no clean filters on `git add`, no line-ending or encoding
# conversion, no diff driver.
ATTRIBUTES = "* -filter -text -ident -working-tree-encoding !diff\n"
GIT_SAFE = (*GIT_QUIET, "-c", "core.fsmonitor=false")
PYTEST_CONFIG = "[pytest]\njunit_family = xunit2\n"
CONFTEST = '''"""Written by agent_lab.grade: the exercise copy goes last on sys.path."""
import sys

sys.path.append({work!r})
'''


class GradeError(Exception):
    """An exercise that can't be graded; none of its code has run."""


@dataclass
class Result:
    passed: bool
    report: str


def _quote(text: str) -> list[str]:
    return [UNTRUSTED + line for line in text.splitlines()] or [UNTRUSTED + "(empty)"]


def _git(work: Path, *args: str) -> str:
    """Git on the copy, with its repo and work tree pinned so `.git/config` can't move them."""
    env = {
        **os.environ,
        "GIT_DIR": str(work / ".git"),
        "GIT_WORK_TREE": str(work),
        "GIT_CONFIG_NOSYSTEM": "1",  # the host's git config can't change the diff
        "GIT_CONFIG_GLOBAL": "/dev/null",
    }
    result = subprocess.run(
        ["git", *GIT_SAFE, *args], cwd=work, env=env, capture_output=True, check=False
    )
    if result.returncode != 0:
        message = result.stderr.decode(errors="replace").strip()
        raise GradeError(f"git {args[0]} on the exercise failed: {message}")
    return result.stdout.decode(errors="replace")


def _diff(work: Path) -> tuple[str, str]:
    """The first commit, and the diff from it to the folder, untracked files included."""
    roots = _git(work, "rev-list", "--max-parents=0", "HEAD").split()
    if len(roots) != 1:
        raise GradeError(f"the exercise's git history should have one first commit, not {roots}")
    (work / ".git/info").mkdir(exist_ok=True)
    (work / ".git/info/attributes").write_text(ATTRIBUTES)
    _git(work, "add", "-A", "--force")  # the copy's index only; ignored files count too
    diff = _git(
        work, "diff", "--cached", "--no-ext-diff", "--no-textconv", "--text", "--no-color", roots[0]
    )
    return roots[0], diff


def _run_pytest(
    grade_dir: Path, work: Path, report: Path, timeout: float
) -> tuple[int | None, str]:
    """Run the hidden tests; the exit code is None on a timeout."""
    command = [
        sys.executable,
        "-I",  # no PYTHON* variables, no user site, no script folder on sys.path
        "-B",  # no .pyc files
        "-m",
        "pytest",
        "-c",
        str(grade_dir / "pytest.ini"),
        "--rootdir",
        str(grade_dir),
        "--confcutdir",
        str(grade_dir),
        "--import-mode=importlib",
        "-p",
        "no:cacheprovider",
        "--junitxml",
        str(report),
        "-q",
        "--tb=short",
        str(grade_dir / "hidden"),
    ]
    env = {key: value for key, value in os.environ.items() if not key.startswith("PYTEST_")}
    env["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
    # Its own process group, so a timeout also kills anything the tests started.
    process = subprocess.Popen(
        command,
        cwd=work,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        start_new_session=True,
    )
    try:
        output, _ = process.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        os.killpg(process.pid, signal.SIGKILL)
        output, _ = process.communicate()
        return None, output.decode(errors="replace")
    return process.returncode, output.decode(errors="replace")


def _outcomes(report: Path) -> list[tuple[str, str, str]]:
    """(test id, outcome, error text) per test case in the JUnit report."""
    cases = []
    for case in ET.parse(report).iter("testcase"):
        test = "::".join(part for part in (case.get("classname"), case.get("name")) if part)
        outcome, text = "PASSED", ""
        for child in case:
            if child.tag in ("failure", "error", "skipped"):
                kind = child.get("type", "")
                outcome = "XFAILED" if kind == "pytest.xfail" else child.tag.upper()
                outcome = {"FAILURE": "FAILED"}.get(outcome, outcome)
                text = "\n".join(t for t in (child.get("message"), child.text) if t)
                break
        cases.append((test, outcome, text))
    return cases


def grade(exercises: Path, name: str, key_root: Path, timeout: float = TIMEOUT) -> Result:
    """Grade `exercises/<name>/` with the hidden tests in `key_root/<name>/`."""
    if not NAME_PATTERN.fullmatch(name):
        raise GradeError(f"unknown exercise {name!r}: a name looks like 01-vague-bug")
    folder = exercises / name
    if not folder.is_dir():
        raise GradeError(f"no exercise folder {folder}")
    if (folder / ".git").is_symlink() or not (folder / ".git").is_dir():
        raise GradeError(f"{folder} has no .git folder of its own, so there is no diff to show")
    key = key_root / name
    if not key.is_dir():
        raise GradeError(f"no answer key folder {key}")
    if not any(key.glob("test_*.py")):
        raise GradeError(f"the answer key {key} has no test_*.py files")

    scratch = Path(tempfile.mkdtemp(prefix=f"grade-{name}-"))
    try:
        work, grade_dir = scratch / "work", scratch / "grade"
        try:
            shutil.copytree(folder, work, symlinks=True)
            shutil.copytree(key, grade_dir / "hidden", symlinks=True)
        except (OSError, shutil.Error) as error:
            raise GradeError(f"could not copy the exercise or its key: {error}") from None
        first, diff = _diff(work)
        (grade_dir / "pytest.ini").write_text(PYTEST_CONFIG)
        (grade_dir / "conftest.py").write_text(CONFTEST.format(work=str(work)))
        report = scratch / "report.xml"
        code, output = _run_pytest(grade_dir, work, report, timeout)
        cases: list[tuple[str, str, str]] = []
        problem = ""
        if code is None:
            problem = f"pytest ran past the {timeout:g}s timeout and was killed"
        elif not report.is_file():
            problem = f"pytest wrote no report (exit code {code})"
        else:
            try:
                cases = _outcomes(report)
            except ET.ParseError as error:
                problem = f"the report is not valid XML: {error}"
    finally:
        shutil.rmtree(scratch, ignore_errors=True)

    passing = sum(outcome == "PASSED" for _, outcome, _ in cases)
    if not problem and not cases:
        problem = "no hidden tests ran"
    elif not problem and code != 0 and passing == len(cases):
        problem = f"pytest exited {code}"  # every test passed, yet pytest reports a problem
    passed = not problem and passing == len(cases)

    lines = [f"grade: {name}, hidden tests from {key}", "", "outcomes:"]
    for test, outcome, text in cases:
        note = "" if outcome == "PASSED" else " (not passed)"
        lines.append(f"{outcome} {test}{note}")
        if text:
            lines += _quote(text)
    if not cases:
        lines.append("(none)")
    exit_code = "timeout" if code is None else str(code)
    lines += ["", f"pytest output (exit code {exit_code}):", *_quote(output)]
    lines += ["", f"diff against the first commit {first[:12]}:", *_quote(diff)]
    verdict = f"{passing} of {len(cases)} hidden tests passed"
    lines += ["", f"grade: passed, {verdict}" if passed else f"grade: not passed, {verdict}"]
    if problem:
        lines[-1] += f"; {problem}"
    return Result(passed, "\n".join(lines))


def main(argv: list[str] | None = None) -> int:
    """Exit 0 when every hidden test passed, 1 when not, 2 when grading couldn't start."""
    parser = argparse.ArgumentParser(description="Grade a finished exercise with its hidden tests.")
    parser.add_argument("name", nargs="?", default="", help="an exercise, like 01-vague-bug")
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="the lab checkout")
    parser.add_argument("--exercises", type=Path, help="the folder that holds exercise folders")
    parser.add_argument("--key-root", type=Path, help=f"answer keys (default <root>/{KEY_ROOT})")
    parser.add_argument("--timeout", type=float, default=TIMEOUT, help="seconds for the tests")
    args = parser.parse_args(argv)
    try:
        if args.exercises is None:
            raise GradeError("no folder given for exercises (--exercises)")
        key_root = args.key_root or args.root / KEY_ROOT
        result = grade(args.exercises, args.name, key_root, args.timeout)
    except GradeError as error:
        print(f"grade: {error}")
        return 2
    print(result.report)
    return 0 if result.passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
