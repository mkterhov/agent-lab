# Stage 0: The ground to learn on

**Status: draft (2026-12-19), waiting for the human's approval.**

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
- a starting state that `make exercise NAME=<nn-slug>` restores, whatever the human did before.

Its **answer key** (what the right change is, the planted traps, how to check) lives in `evals/datasets/practice/<nn-slug>/`, which is protected, so agents can't quietly change the answers. Later the same keys grade the dev agents. Because the Builder can't write protected files, it drafts each key in its report; the orchestrator shows the draft to the human and writes it into `evals/datasets/` only after they approve.

A Claude Code session started in `practice/` must not be able to read the answer keys. A deny rule in `practice/.claude/settings.json` is the planned mechanism. It's a settings file, so the human approves it, and a test session checks that a read is actually refused.

The first three exercises feed Stage 1:
1. **A bug report** with a vague description: practises giving Claude Code the right context.
2. **A small feature** that touches several files: practises planning and splitting the work.
3. **A refactor with a trap**: the tests still pass but the behavior changes. Practises checking the agent's output.
