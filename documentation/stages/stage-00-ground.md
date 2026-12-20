# Stage 0: The ground to learn on

**Status:** current, approved by the human (2026-12-19).

Every later section needs two things: a book the site can show, and a practice project to learn on. This stage builds both, and writes the book's front matter. Acceptance criteria are in the roadmap; the work is in [stage-00-todo.md](stage-00-todo.md).

## The book in the site

The site builder (`src/agent_lab/site.py`) already renders journal posts, practice notes and concept notes, escapes raw HTML and strips unsafe links (tests in `tests/test_site.py`). This stage adds the book: sections from `book/` with the front matter in `AGENTS.md`, ordered by `book/outline.md`, with previous and next links and a table of contents. Callouts are blockquotes that start with `[!note]`, `[!watch-out]`, `[!inside-claude-code]`, `[!question]` or `[!your-note]`, each with its own color and label. The same escaping rules apply: a callout is styled, never trusted.

## The practice project

A small but realistic app, separate from the lab's code, in `practice/`. The draft choice is an **expense splitter**: groups, members, shared expenses and who owes whom, stored in SQLite, with a small CLI and its own tests. It has enough real logic (rounding, currencies, settling debts) for bugs that matter, and it's small enough to read in an evening. The human may pick something else.

Rules for it:
- Python, standard library plus `pytest`; no new dependency for the lab. Its tests run with `make practice-test`.
- It's ordinary code a team might write, not a toy and not perfect. Some messiness is the point.
- It never imports `agent_lab` or `lab_harness`.

## Exercises

Each exercise lives in `practice/exercises/<nn-slug>/`:
- `brief.md`: what to do, written like a ticket, plus the one Claude Code skill it practises;
- a `start` file naming the commit whose `practice/` tree is the starting state. `make exercise NAME=<nn-slug>` copies that state into the exercise's own folder outside the lab, with a fresh one-commit git history, and `make grade NAME=<nn-slug>` runs the hidden tests on a copy of that folder when the human is done (decision: [Exercises run outside the lab](../decisions/2026-12-20-exercises-run-outside-the-lab.md)).

Its **answer key** (what the right change is, the planted traps, the hidden tests) lives in `evals/datasets/practice/<nn-slug>/`, which is protected, so agents can't quietly change the answers. Later the same keys grade the dev agents. Because the human also does the exercises, the key is written without them reading it first: the Builder drafts it, the Evaluator checks that its hidden tests fail on the starting state and pass on a reference fix, the orchestrator writes it, and the human reviews it after doing the exercise (approved 2026-12-21).

A Claude Code session started in an exercise folder must not be able to read the lab. The folder's `.claude/settings.json` is filled in from a protected template, `evals/graders/practice/exercise-settings.json`, whose deny rules block the lab by absolute path. A canary check, run by the human, confirms that a read is actually refused.

The first three exercises feed Stage 1:
1. **A bug report** with a vague description: practises giving Claude Code the right context.
2. **A small feature** that touches several files: practises planning and splitting the work.
3. **A refactor with a trap**: the tests still pass but the behavior changes. Practises checking the agent's output.
