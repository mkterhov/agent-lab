"""The Makefile's commands, run for real with a stand-in for Docker.

NAME and ARGS come from whoever types the command. They must reach the program
as plain words and never run as shell text. The stand-in writes down what it was
asked to run, so these tests need no container.
"""

import os
import shutil
import subprocess
from pathlib import Path

import pytest

MAKEFILE = Path(__file__).resolve().parents[1] / "Makefile"
FAKE_DOCKER = """#!/bin/sh
for word in "$@"; do printf '%s\\0' "$word"; done >> "$FAKE_LOG"
"""
# Each would create a file named `pwned` if any part ran as a command.
PAYLOADS = [
    "x;touch pwned",
    "x && touch pwned",
    "$(touch pwned)",
    "$$(touch pwned)",
    "`touch pwned`",
    '"; touch pwned; "',
    "'; touch pwned; '",
    "$(shell touch pwned)",
    "x\ntouch pwned",
]


class Lab:
    def __init__(self, tmp_path: Path) -> None:
        self.root = tmp_path / "lab"
        self.root.mkdir()
        shutil.copy(MAKEFILE, self.root / "Makefile")
        self.exercises = tmp_path / "exercises"
        self.log = tmp_path / "docker.log"
        fake = tmp_path / "bin" / "docker"
        fake.parent.mkdir()
        fake.write_text(FAKE_DOCKER)
        fake.chmod(0o755)
        self.env = {
            "PATH": f"{fake.parent}:{os.environ['PATH']}",
            "HOME": str(tmp_path / "home"),
            "FAKE_LOG": str(self.log),
            "LAB_PRACTICE_DIR": str(self.exercises),
        }

    def make(self, *words: str, **env: str) -> subprocess.CompletedProcess[str]:
        self.log.unlink(missing_ok=True)
        return subprocess.run(
            ["make", *words],
            cwd=self.root,
            env=self.env | env,
            capture_output=True,
            text=True,
            check=False,
        )

    def docker_words(self) -> list[str]:
        return self.log.read_text().split("\0")[:-1] if self.log.exists() else []


@pytest.fixture
def lab(tmp_path: Path) -> Lab:
    assert shutil.which("make"), "make is missing from the image; run `make build` once"
    return Lab(tmp_path)


@pytest.mark.parametrize("payload", PAYLOADS)
@pytest.mark.parametrize("target", ["exercise", "exercise-test", "grade"])
def test_makefile_name_is_never_run_as_a_command(
    lab: Lab, tmp_path: Path, target: str, payload: str
) -> None:
    lab.make(target, f"NAME={payload}")

    assert not list(tmp_path.rglob("pwned"))
    if target != "exercise-test":  # that one stops before Docker: no such folder
        assert lab.docker_words()[-1] == payload  # one word, unchanged


@pytest.mark.parametrize("payload", PAYLOADS)
@pytest.mark.parametrize("target", ["test", "practice-test", "exercise-test"])
def test_makefile_args_are_never_run_as_a_command(
    lab: Lab, tmp_path: Path, target: str, payload: str
) -> None:
    (lab.exercises / "01-x").mkdir(parents=True)
    lab.make(target, "NAME=01-x", f"ARGS={payload}")

    assert not list(tmp_path.rglob("pwned"))


def test_makefile_args_keep_quoted_words_together(lab: Lab) -> None:
    assert lab.make("test", 'ARGS=-k "a or b"').returncode == 0
    assert lab.docker_words()[-3:] == ["pytest", "-k", "a or b"]


@pytest.mark.parametrize("target", ["exercise", "grade"])
def test_makefile_ignores_a_name_from_the_shell(lab: Lab, target: str) -> None:
    # WSL sets NAME to the machine's hostname.
    lab.make(target, NAME="my-laptop")
    assert lab.docker_words()[-1] == ""


def test_makefile_exercise_test_ignores_a_name_from_the_shell(lab: Lab) -> None:
    (lab.exercises / "my-laptop").mkdir(parents=True)
    assert lab.make("exercise-test", NAME="my-laptop").returncode != 0
    assert lab.docker_words() == []


@pytest.mark.parametrize("target", ["exercise", "grade", "test", "practice-test"])
def test_makefile_creates_the_exercise_folder_before_docker_would(lab: Lab, target: str) -> None:
    lab.make(target, "NAME=01-x")
    assert lab.exercises.is_dir()


def test_makefile_exercise_passes_real_host_paths(lab: Lab, tmp_path: Path) -> None:
    # A link that leads into the lab must arrive as the place it points to.
    inside = lab.root / "inside"
    inside.mkdir()
    link = tmp_path / "link"
    link.symlink_to(inside)

    lab.make("exercise", "NAME=01-x", LAB_PRACTICE_DIR=str(link))

    words = lab.docker_words()
    assert words[words.index("--host-into") + 1] == str(inside.resolve())
    assert words[words.index("--lab-dir") + 1] == str(lab.root.resolve())


def test_makefile_exercise_test_runs_in_the_exercise_folder(lab: Lab) -> None:
    (lab.exercises / "01-x").mkdir(parents=True)
    assert lab.make("exercise-test", "NAME=01-x", "ARGS=-k balance").returncode == 0

    words = lab.docker_words()
    assert words[words.index("-w") + 1] == "/exercises/01-x"
    assert words[-2:] == ["-k", "balance"]


@pytest.mark.parametrize("name", ["", "02-missing", "..", "../lab", "/etc", "01-x/.."])
def test_makefile_exercise_test_refuses_anything_but_an_exercise_folder(
    lab: Lab, name: str
) -> None:
    (lab.exercises / "01-x").mkdir(parents=True)
    result = lab.make("exercise-test", f"NAME={name}")

    assert result.returncode != 0
    assert "exercise-test:" in result.stdout
    assert lab.docker_words() == []
    assert [path.name for path in lab.exercises.iterdir()] == ["01-x"]
