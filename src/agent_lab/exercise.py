"""Create an exercise's own folder, outside the lab: `make exercise NAME=<nn-slug>`.

An exercise is a folder `practice/exercises/<nn-slug>/` holding the brief the
human reads (`README.md`) and a one-line file `start` naming the commit whose
`practice/` tree is the starting state. Its answer key lives under
`evals/datasets/practice/`, and this module never goes there.

Why a separate folder and not a restore into practice/: a Claude Code session
started inside the lab could find the answer in the lab itself. The start
commit and a plain `git diff` show the planted change, and the lab's
`AGENTS.md` and `CLAUDE*.md` above practice/ are loaded into the session. So
the exercise folder gets:

- the start commit's `practice/` tree, minus `exercises/` (other briefs and
  their start hashes) and `.claude/` (the lab's own settings, if any);
- the brief, as `EXERCISE.md`;
- `.claude/settings.json`, filled in from a settings template whose deny rules
  keep the session out of the lab (the template is protected, so it is passed
  in by path and never written here);
- a new git repository whose only commit is that state, so its history holds
  nothing from the lab, not even the start commit's hash.

Everything is checked before anything is written, and the folder is built in a
scratch folder next to the destination and moved into place at the end, so a
failure leaves no half-made exercise. An existing exercise folder is only
replaced when asked, because it holds the human's work.
"""

import argparse
import io
import json
import posixpath
import re
import shutil
import subprocess
import tarfile
import tempfile
from pathlib import Path

PRACTICE = "practice"
EXERCISES = "exercises"
LEFT_OUT = (EXERCISES, ".claude")
BRIEF = "EXERCISE.md"
SETTINGS = Path(".claude/settings.json")
TEMPLATE = Path("evals/graders/practice/exercise-settings.json")
LAB_DIR = "{{LAB_DIR}}"
LAB_PROJECT_KEY = "{{LAB_PROJECT_KEY}}"
NAME_PATTERN = re.compile(r"\d{2}-[a-z0-9]+(?:-[a-z0-9]+)*")
# The new repo's one commit. A fixed identity, so it works without a git config.
GIT_IDENTITY = ("-c", "user.name=Agent Lab", "-c", "user.email=agent-lab@localhost")
GIT_QUIET = ("-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null")
# Characters that would change what a permission rule like `Read(/<path>/**)` means.
RULE_CHARACTERS = set("()*?[]")


class ExerciseError(Exception):
    """An exercise folder that can't be created; nothing has been written."""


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


def project_key(lab_dir: str) -> str:
    """The name Claude Code gives the lab's folder under `~/.claude/projects/`.

    Observed on this machine: `/home/u/projects/agent-lab` becomes
    `-home-u-projects-agent-lab`. That other characters (dots, underscores) also
    become `-` is an assumption, not checked.
    """
    return re.sub(r"[^A-Za-z0-9-]", "-", lab_dir)


def _start_commit(root: Path, name: str) -> str:
    known = list_exercises(root)
    if name not in known:
        listed = ", ".join(known) if known else "none yet"
        raise ExerciseError(f"unknown exercise {name!r}. Exercises: {listed}")
    folder = root / PRACTICE / EXERCISES / name
    if not (folder / "README.md").is_file():
        raise ExerciseError(f"{name} has no brief ({folder / 'README.md'})")
    commit = (folder / "start").read_text().strip()
    if not re.fullmatch(r"[0-9a-f]{7,40}", commit):
        raise ExerciseError(f"{name}/start should hold a commit hash, not {commit!r}")
    return commit


def _git(where: Path, *args: str) -> bytes:
    result = subprocess.run(["git", "-C", str(where), *args], capture_output=True, check=False)
    if result.returncode != 0:
        raise ExerciseError(f"git {' '.join(args[:1])} failed: {result.stderr.decode().strip()}")
    return result.stdout


def _settings(template: Path, lab_dir: str) -> str:
    """The template with the lab's paths filled in, checked to be valid JSON."""

    def as_json_text(value: str) -> str:
        return json.dumps(value)[1:-1]  # escaped for use inside a JSON string

    text = template.read_text()
    text = text.replace(LAB_DIR, as_json_text(lab_dir))
    text = text.replace(LAB_PROJECT_KEY, as_json_text(project_key(lab_dir)))
    try:
        json.loads(text)
    except json.JSONDecodeError as error:
        raise ExerciseError(f"settings from {template} are not valid JSON: {error}") from None
    return text


def _host_path(lab_dir: str) -> str:
    """The lab's host path in the one form the deny rules can use, or an error.

    A trailing slash is dropped (it would give `Read(//lab//**)`). Anything else
    that is not already plain is refused rather than rewritten: `..` or `.`
    segments, doubled slashes, a newline, and the characters that are pattern
    syntax in a permission rule. A rule that silently matched another path would
    leave the lab open.
    """
    path = lab_dir.rstrip("/")
    if not path.startswith("/") or "\n" in path:
        raise ExerciseError(f"the lab's host path must be absolute, not {lab_dir!r}")
    if posixpath.normpath(path) != path or path.startswith("//"):
        raise ExerciseError(
            f"the lab's host path must be plain (no '..', '.' or '//'), not {lab_dir!r}"
        )
    found = sorted(RULE_CHARACTERS & set(path))
    if found:
        raise ExerciseError(
            f"the lab's host path can't hold {' '.join(found)} (they change what a "
            f"permission rule matches): {lab_dir!r}"
        )
    return path


def _inside(path: Path, folder: Path) -> bool:
    return path == folder or path.is_relative_to(folder)


def _check_destination(
    dest: Path, host_dest: Path | None, root: Path, lab_dir: str, replace: bool
) -> None:
    # In Docker the lab is /app and the exercises are /exercises, so only the host
    # paths show that one folder is inside the other.
    for place in (dest, host_dest):
        if place is None:
            continue
        for lab in (root.resolve(), Path(lab_dir)):
            if _inside(place, lab) or _inside(lab, place):
                raise ExerciseError(
                    f"{place} is inside the lab checkout ({lab}); use a folder outside"
                )
    if (dest.exists() or dest.is_symlink()) and not replace:
        raise ExerciseError(
            f"{dest} already exists and may hold your work; pass --replace to start over"
        )


def _export(root: Path, commit: str, into: Path) -> Path:
    """Write the commit's practice/ tree, minus the left-out folders, reading only git objects."""
    excluded = [f":(exclude){PRACTICE}/{name}" for name in LEFT_OUT]
    archive = _git(root, "archive", "--format=tar", commit, "--", PRACTICE, *excluded)
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        tar.extractall(into, filter="data")
    return into / PRACTICE


def _commit_starting_state(folder: Path) -> None:
    _git(folder, "init", "-q", "-b", "main")
    _git(folder, "add", "-A", "--force")  # no .gitignore or global excludes drop a file
    _git(folder, *GIT_IDENTITY, *GIT_QUIET, "commit", "-q", "-m", "Starting state")


def _move_into_place(folder: Path, dest: Path, old: Path) -> None:
    """Put the new folder at dest. An old folder there goes to `old` (in scratch,
    deleted afterwards) and comes back if the move fails, because it holds the
    human's work."""
    if dest.exists() or dest.is_symlink():
        dest.rename(old)
    try:
        folder.rename(dest)
    except OSError as error:
        if old.exists() or old.is_symlink():
            old.rename(dest)
        raise ExerciseError(f"could not move the new folder to {dest}: {error}") from None


def create(
    root: Path,
    name: str,
    into: Path | None,
    template: Path,
    lab_dir: str,
    replace: bool = False,
    host_into: str | None = None,
) -> Path:
    """Create `into/<name>/`, the exercise's own folder and git repo. Returns its path.

    `root` is the lab checkout as this process sees it; `lab_dir` is the same
    checkout's path on the host, which goes into the settings' deny rules (in
    Docker the two differ). `host_into` is the host path of `into`, when that
    differs too.
    """
    if not NAME_PATTERN.fullmatch(name):
        listed = ", ".join(list_exercises(root)) or "none yet"
        raise ExerciseError(f"unknown exercise {name!r}. Exercises: {listed}")
    if not template.is_file():
        raise ExerciseError(
            f"settings template {template} is missing. It holds the deny rules that keep "
            "an exercise session out of the lab, and the human must approve it first"
        )
    lab_dir = _host_path(lab_dir)
    if into is None:
        raise ExerciseError("no folder given for exercises (--into)")
    settings = _settings(template, lab_dir)
    commit = _start_commit(root, name)
    brief = (root / PRACTICE / EXERCISES / name / "README.md").read_bytes()
    dest = (into / name).resolve()
    host_dest = None
    if host_into is not None:
        if not posixpath.isabs(host_into):
            raise ExerciseError(f"the exercise folder's host path must be absolute: {host_into!r}")
        host_dest = Path(posixpath.normpath(host_into)) / name
    _check_destination(dest, host_dest, root, lab_dir, replace)
    try:
        _git(root, "cat-file", "-e", f"{commit}^{{commit}}")
    except ExerciseError:
        raise ExerciseError(f"commit {commit} is not in this clone (a shallow clone?)") from None

    dest.parent.mkdir(parents=True, exist_ok=True)
    scratch = Path(tempfile.mkdtemp(prefix=f".{name}-", dir=dest.parent))
    try:
        folder = _export(root, commit, scratch)
        folder.mkdir(exist_ok=True)  # a start commit with an empty practice/
        if (folder / BRIEF).exists():
            raise ExerciseError(f"the starting state already has a {BRIEF}")
        (folder / BRIEF).write_bytes(brief)
        (folder / SETTINGS).parent.mkdir()
        (folder / SETTINGS).write_text(settings)
        _commit_starting_state(folder)
        _move_into_place(folder, dest, scratch / "replaced")
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    return dest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Create an exercise's folder outside the lab.")
    parser.add_argument("name", nargs="?", default="", help="an exercise, like 01-vague-bug")
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="the lab checkout")
    parser.add_argument("--into", type=Path, help="the folder that holds exercise folders")
    parser.add_argument("--host-into", help="the path of --into on the host, if it differs")
    parser.add_argument("--lab-dir", default="", help="the lab checkout's path on the host")
    parser.add_argument("--template", type=Path, help=f"settings template (default {TEMPLATE})")
    parser.add_argument("--replace", action="store_true", help="throw away an existing folder")
    args = parser.parse_args(argv)
    template = args.template or args.root / TEMPLATE
    try:
        dest = create(
            args.root,
            args.name,
            args.into,
            template,
            args.lab_dir,
            args.replace,
            args.host_into,
        )
    except ExerciseError as error:
        print(f"exercise: {error}")
        return 1
    print(f"exercise: created {dest}. Start Claude Code there; it is not in the lab.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
