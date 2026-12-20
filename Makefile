COMPOSE := docker compose
RUN := $(COMPOSE) run --rm app

.PHONY: init build lock sync shell test practice-test exercise lint format typecheck check site serve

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
	$(RUN) uv run pytest $(ARGS)

# The practice project has its own pytest.ini; running from practice/ makes it the rootdir.
practice-test:
	$(RUN) bash -c 'cd practice && uv run pytest $(ARGS)'

# Create an exercise's own folder and git repo outside the lab (Task 3 wires the folder in).
# NAME is taken only from the command line: make would otherwise read the shell's
# NAME variable, which WSL sets to the machine's hostname.
exercise:
	$(RUN) uv run python -m agent_lab.exercise $(if $(filter command line,$(origin NAME)),$(NAME))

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
	$(COMPOSE) run --rm --service-ports app python -m http.server 8000 --bind 0.0.0.0 --directory site
