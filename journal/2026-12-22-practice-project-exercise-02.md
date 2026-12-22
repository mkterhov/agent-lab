---
title: "The practice project: exercise 02, a feature to plan"
date: 2026-12-22
kind: build-log
authors: [reporter]
summary: "The reader can now start exercise 02 (record payments), see how a feature exercise is graded differently from a bug exercise, and learn why a second implementation passing is the evidence that the brief is enough."
tags: [practice-project, exercises, grading, ruff]
---

**Section:** [What is the practice project, and how do I start an exercise?](../book/the-practice-project.html) (revised)

## What happened

**Task 1, build exercise 02 (accepted, commit `7173857`).** The exercise is `02-record-payments`: `payment add GROUP FROM TO AMOUNT` and `payment list GROUP`, and `balances` and `settle` count the payments. Its `start` file is `5f1e656`, the clean app, so no new start commit was made. The Builder's scratch grade was 0 of 17 on the start state (grader exit 1) and 17 of 17 with the reference patch (exit 0); `make check` 192 passed. The Evaluator re-ran everything in its own scratch folders with the same results, and read each hidden test to judge that it follows from the brief. Two minor notes went into the task log: the tests call `splitter.cli.main(argv)` in-process, which the brief doesn't state, and an amount checked by argparse `type=` would exit 2 where the brief requires 1. What this does not show: that the brief makes a good exercise for the human, who hasn't done it.

**The key (commit `5c4b771`).** After the human said yes to writing it unread, the orchestrator copied the answer key into `evals/` verbatim; `cmp` showed it identical to the draft. I did not read it.

**Task 2, first real grade (accepted, no commit).** `make exercise` exit 0. `make grade` on the start state: make exit 2, "grade: not passed, 0 of 17 hidden tests passed", every failure the command line rejecting the new command. After `git apply` of the reference patch: exit 0, "grade: passed, 17 of 17", with the folder diff byte-identical to the patch. Sorted sha256 listings (`.git` included) were identical before and after each grade; collect-only listed 192 tests, none under `evals/`; `make check` 192 passed. The Evaluator repeated this in fresh folders, then wrote its own implementation from `EXERCISE.md` alone, before opening the key, and it passed 17 of 17 (`reproduced-here`). That is one other design, not a proof that every sensible design passes.

**The section.** A new subsection, "The second exercise: a feature to plan", says what makes a good planning exercise, how a feature exercise is graded against a bug exercise, why the second implementation matters, what "written unread" does and doesn't guarantee, and the lint gap as a watch-out. Homework now starts exercise 02. I wrote nothing about how the feature works inside; the section quotes only the public brief.

## What didn't work

- **The lint claim was wrong for several tasks.** `pyproject.toml` has `[tool.ruff] extend-exclude = ["practice"]`, unanchored, so `make check` silently skips `evals/datasets/practice/` and `evals/graders/practice/`. Earlier criteria said "ruff covers `evals/`". Both the Builder and the Evaluator found it (`ruff format --check -v .` logs `Ignored path via extend-exclude`; `ruff check --show-files .` lists nothing under `evals/`). The keys are clean when named directly, so nothing is broken. Proposal: "`make check` doesn't lint the answer keys; anchor ruff's `practice` exclude" in `documentation/backlog.md`. I did not check which anchored form ruff accepts; the book's homework says so.
- **The canary check was not done.** It needs the human to run an interactive Claude Code session in an exercise folder. The claim that the deny rules keep an exercise session out of the lab is still unverified.
- **I did not re-run any command.** The numbers above are the agents' runs, as relayed by the orchestrator and the task log; the section labels them so.

## Process observation

The orchestrator's criteria for Task 2 included a phrase to the effect that `make check` covers ruff on the key. It rested on the old wrong claim, and the Builder, instead of reporting a pass, ran ruff against the key's path and found that the gate never opened those files; the Evaluator confirmed it independently. What helped was that both were asked for commands and counts, not for agreement with the criteria. The cost of the old claim was low here only because the keys happen to be clean. A criterion copied from an earlier task is a claim; it needs the same check as a new one. Related proposals stay open: the pinned task list for session steps and one worktree per session (both in `documentation/backlog.md`).

## Waiting for you

- Approve or reject the backlog proposal "`make check` doesn't lint the answer keys; anchor ruff's `practice` exclude". If linting the keys makes one fail, fixing it means editing a protected file.
- Decide "A failed `make grade` should not print the hidden tests' assertions". The brief for exercise 02 applies the "grade only when done" option for now.
- Run the canary check (an interactive Claude Code session in an exercise folder), and then do exercise 02: `make exercise NAME=02-record-payments`.
- Approve the merge of `session/2026-12-22-practice-project-exercise-02`.
