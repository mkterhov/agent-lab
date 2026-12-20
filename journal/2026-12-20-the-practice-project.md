---
title: "The practice project: the expense splitter and make exercise"
date: 2026-12-20
kind: build-log
authors: [reporter]
summary: "The reader can now see what the practice project is, run its tests, and know how an exercise will be started and reset."
tags: [book, practice, exercises, front-matter, testing]
---

**Section:** [The practice project](../book/the-practice-project.md) (new)

## What happened

**Outline entry.** The human approved in this session adding "What is the practice project, and how do I start an exercise?" to `book/outline.md` as the third front-matter entry (as passed on by the orchestrator, not re-confirmed by the Reporter). The line is added; the build checks section questions against the outline, so it had to exist.

**Task 1, commit `8b12577`: the expense splitter.** `practice/splitter/` (money, ledger, store, cli; standard library only) with 67 tests run by `make practice-test`, walled off from the lab (an import check, the lab's `testpaths`, ruff `extend-exclude`). Verdict accepted. Evaluator: `make practice-test` 67 passed, `make check` 111 passed, 0 practice tests collected by the lab run, CLI smoke and error paths, a throwaway 20,000-case fuzz (not committed). The fuzz and smoke runs are the orchestrator's report of the Evaluator's work; the Reporter did not re-run them.

**Task 2, commit `0cc4bfc`: `make exercise NAME=<nn-slug>`.** `src/agent_lab/exercise.py` restores `practice/` from the commit in an exercise's `start` file. Verdict accepted. Evaluator: `-k exercise` 9 passed, `make check` 120 passed, `make practice-test` 67 passed, `make exercise NAME=nope` exits non-zero listing "none yet", plain `make exercise` ignores the hostname `NAME`. 6 of 7 mutants killed; 5 safety probes passed. Not run: a real restore, because no exercise exists.

**The section.** Written from the diff and the files it touches. The excerpts (`split_by_weights`, `settle_up`, `restore`, the `practice-test` target) are from the committed code. Homework results are labelled expected; the app output was worked out by hand, not run.

**Revisions.** The orchestrator ran the homework afterwards (`make site` and `make check` passed with 120 passed; the CLI steps matched the hand-worked output; the break-it step failed tests including `test_weighted_split_adds_up_exactly`), and the section now labels those as observed. Also revised for staleness: [How a session works](../book/how-a-session-works.md) ("second and last section of the front matter" now says second of three) and [How to read this book](../book/how-to-read-this-book.md) (the front-matter list now names the third section). Both already carried 2026-12-20 in `revised`.

## What didn't work

- The Builder of task 2 found, by mutating its own code, that its "never reads `evals/`" test passed while the code listed `evals/`: `chmod 000` was too weak because `rglob` skips unreadable folders silently. Fixed with an audit hook.
- The Evaluator's surviving mutant: the copy step's skip of the kept folders is untested, because the fixture's start commit has no `practice/exercises/`.
- WSL sets `NAME` to the hostname, which `make` reads as its own variable. The Makefile now takes `NAME` only from the command line.
- Open follow-ups, none blocking: `test_store.py`'s "nothing is saved" never reaches the rollback; confusing CLI errors for an empty group or duplicate `--among` names; `$(NAME)` and `$(ARGS)` are not quoted in the Makefile (shell injection on the host if an agent passes a crafted name); `practice/` as a symlink is unguarded; a failure after the clear step leaves `practice/` part-restored until rerun.
- The Builder ticked the TODO item before evaluation; it was corrected (the TODO now says "evaluated").
- The claim that a session in `practice/` can't read an answer key is unproven (see below).

## Process observation

Mutation testing by hand helped most. The Builder's own mutant exposed a test that could not fail, and the Evaluator's seven mutants found a second gap that a passing suite and `make check` had both missed. Plain pass counts (120 passed) would have hidden both. Evidence: the Builder's report and the Evaluator's 6-of-7 result above. The cost was that the mutants were run by hand and are not repeatable; the survivor remains until a fixture is added.

## Waiting for you

- **The merge** of `day/2026-12-20-2` into `main`.
- **The settings proposal** (`documentation/backlog.md`, "`practice/.claude/settings.json` denies reads of the answer keys"): confirm the path syntax from a session started in `practice/`, and whether a `Read` deny also stops `cat`. Settings files are protected, so no agent can write it. This session's answer to why it is yours: a tool that can edit its own rules, grader or answer key can't be trusted to follow them. Not urgent until exercise 01.
- **Outline approval** is recorded above; nothing further needed.
- Whether to schedule the follow-ups (quoting in the Makefile is the one with a security angle).
