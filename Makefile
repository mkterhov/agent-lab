COMPOSE := docker compose

# The host folder that holds exercise folders, mounted at $(EXERCISES) in the
# container. Exported so Compose mounts the same folder this Makefile creates.
# Created before every run: Docker would otherwise create a missing one as root.
export LAB_PRACTICE_DIR := $(or $(value LAB_PRACTICE_DIR),$(HOME)/agent-lab-practice)
EXERCISES := /exercises
RUN := mkdir -p "$$LAB_PRACTICE_DIR" && $(COMPOSE) run --rm app

# Values from the command line reach the recipes only through the environment,
# as "$$VAR", never pasted into the shell text, so a crafted value can't run
# commands. $(value ...) keeps make from expanding a $(shell ...) inside them, and
# unexport stops make expanding them when it passes command-line variables on.
# NAME is taken only from the command line: make would otherwise read the shell's
# NAME variable, which WSL sets to the machine's hostname.
unexport NAME ARGS
exercise exercise-test grade: export LAB_NAME := $(if $(filter command line,$(origin NAME)),$(value NAME))
exercise: export LAB_HOST_DIR := $(CURDIR)
# ARGS is split into words by xargs, which honours quotes and backslashes but runs
# nothing: ARGS='-k "a or b"' works, ARGS='x; touch y' is just two odd words.
test practice-test exercise-test: export LAB_ARGS := $(value ARGS)

.PHONY: init build lock sync shell test practice-test exercise exercise-test grade lint format typecheck check site serve

init:
	@test -f .env || cp .env.example .env
	@mkdir -p $(HOME)/.config/anthropic
	$(COMPOSE) build
	$(RUN) uv lock
	$(MAKE) build

build:
	$(COMPOSE) build

lock:
	$(RUN) uv lock

sync:
	$(RUN) uv sync

shell:
	$(RUN) bash

test:
	mkdir -p "$$LAB_PRACTICE_DIR" && printf '%s' "$$LAB_ARGS" | xargs $(COMPOSE) run --rm -T app uv run pytest

# The practice project has its own pytest.ini; running from practice/ makes it the rootdir.
practice-test:
	mkdir -p "$$LAB_PRACTICE_DIR" && printf '%s' "$$LAB_ARGS" | xargs $(COMPOSE) run --rm -T -w /app/practice app uv run pytest

# Create an exercise's own folder and git repo in the host's exercise folder.
# Its real path on the host, links followed, goes along so a folder inside the lab is refused.
exercise:
	$(RUN) uv run python -m agent_lab.exercise --into $(EXERCISES) --host-into "$$(cd "$$LAB_PRACTICE_DIR" && pwd -P)" --lab-dir "$$LAB_HOST_DIR" -- "$$LAB_NAME"

# Run the tests you can see in an exercise's folder. The folder is checked first,
# because Docker creates a missing working folder, owned by root. No cache is
# written, so the exercise's folder stays as you left it.
exercise-test:
	@case "$$LAB_NAME" in ''|.*|*/*) echo "exercise-test: name an exercise, like NAME=01-vague-bug"; exit 1;; esac; \
	test -d "$$LAB_PRACTICE_DIR/$$LAB_NAME" || { echo "exercise-test: no folder $$LAB_PRACTICE_DIR/$$LAB_NAME; run make exercise first"; exit 1; }
	printf '%s' "$$LAB_ARGS" | xargs $(COMPOSE) run --rm -T -w "$(EXERCISES)/$$LAB_NAME" app uv run --project /app pytest -p no:cacheprovider

# Grade a finished exercise in the host's exercise folder with its hidden tests.
grade:
	$(RUN) uv run python -m agent_lab.grade --exercises $(EXERCISES) -- "$$LAB_NAME"

lint:
	$(RUN) uv run ruff check .
	$(RUN) uv run ruff format --check .

format:
	$(RUN) uv run ruff format .
	$(RUN) uv run ruff check --fix .

typecheck:
	$(RUN) uv run mypy

check: lint typecheck test

site:
	$(RUN) uv run python -m agent_lab.site

serve: site
	mkdir -p "$$LAB_PRACTICE_DIR" && $(COMPOSE) run --rm --service-ports app python -m http.server 8000 --bind 0.0.0.0 --directory site
