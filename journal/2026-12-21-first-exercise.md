---
title: "The practice project: the first exercise, and a key nobody read"
date: 2026-12-21
kind: build-log
authors: [reporter]
summary: "Exercise 01 exists with its brief, starting state and answer key, and make exercise and make grade ran end to end on it for the first time, with the human kept unspoiled."
tags: [practice, exercises, grader, evals]
---

**Section:** [What is the practice project, and how do I start an exercise?](../book/the-practice-project.html) (revised)

This log, like the section, does not describe the planted problem. It describes the exercise only at the level of its brief.

## What happened

**Task 1: exercise 01, "a vague bug report"** (practises giving Claude Code the right context). Commits: start commit `c148c3b` (the planted state of `practice/`), restore `5f1e656` (`practice/` back to the clean app), brief and `start` file `6487d53`. The Builder also returned a draft answer key (hidden tests that go only through the CLI, and a reference fix as a patch) in its report, not into `evals/`. Verdict: accepted. Evidence (`reproduced-here`, the Evaluator's own re-runs): `make exercise NAME=01-vague-bug` with a scratch `LAB_PRACTICE_DIR` exited 0; the folder had `EXERCISE.md`, a `.claude/settings.json` that parses with 6 deny rules (3 for `//<lab path>/**`, 3 for `~/.claude/projects/<lab key>/**`), no `exercises/`, `AGENTS.md` or `CLAUDE*.md`, one commit, a clean status, and `grep -r` for the start hash found nothing. The practice app's 67 tests pass on the start state. The scratch key graded exit 1 on the start state ("3 of 6") and exit 0 with the reference patch ("6 of 6"). `make check`: 192 passed. What this does not show: that the brief makes a good exercise, which nobody has tried.

**Between tasks: the key was written unread.** The key is protected. You approved writing it without reading it, and the orchestrator wrote it verbatim into `evals/datasets/practice/01-vague-bug/` and `evals/datasets/practice/references/01-vague-bug.patch` (`5f5fced`). `diff -r` against the graded draft: identical; ruff clean in place. The patch sits outside the hidden-test folder so `grade` doesn't copy the fix into graded runs. Your approval covered writing it, not its content, so the "approve the answer keys" item in the stage TODO stays open.

**Task 2: the first real `make grade` end to end** (`029ce3a`), and `practice/exercises/README.md` now lists `01-vague-bug`. Verdict: accepted. Evidence (`reproduced-here`, the Evaluator): in a fresh folder, `make grade NAME=01-vague-bug` on the start state printed "grade: not passed, 3 of 6 hidden tests passed" with FAILED lines naming hidden tests; the grader exits 1 and `make` reports 2. After `git apply` of the reference patch: "grade: passed, 6 of 6", and the diff shown was exactly the fix. A sorted listing of every file (path, type, mode, size, mtime, owner, sha256; 148 lines, `.git` included) was identical before and after each of three grades. The Evaluator wrote its own fix, in a different file and approach, and it passed 6 of 6, so the hidden tests check behaviour and not one implementation. `pytest --collect-only` lists nothing under `evals/`. `make check`: 192 passed. 3 of the 6 hidden tests pass on the start state on purpose: they guard against fixes that go too far.

**Stage TODO** (`documentation/stages/stage-00-todo.md`): ticked the two `make exercise` and `make grade` items and "Exercise 01", with the evidence above. Left open: the canary check, and the human task "approve the answer keys".

## What didn't work

- The Planner's wording was off in two places: "exits 1" (make reports 2 for any failed recipe; the grader itself exits 1) and "six deny rules containing the lab path" (only three can, by the approved template). Both are in the backlog as a proposal. The Evaluators judged the work, not the wording.
- A failed grade prints the hidden tests' assertion output, which hints at the answer to anyone who grades early. This is a design flaw for the human's use of the exercise, and `grade.py` is protected (proposal 1 below).
- The canary check still hasn't run. "A session in an exercise folder can't read the lab" stays an unverified claim.
- An uncommitted backlog proposal of unknown origin appeared in the working tree during the session. The orchestrator kept it out of every commit, and I did not touch it.

## Process observation

Keeping one human unspoiled changed how the session ran. Every report had to be split into a spoiler-free part and an orchestrator-only part, and the Reporter was handed a net diff that excludes `evals/` and nets out the start commit, so this section could be written without anyone describing the planted problem. It worked: I wrote the section and this log from the net diff and the verdicts, without seeing the key or the planted change. The costs were visible too: the review leaned on what the commands showed (3 of 6, then 6 of 6, byte-identical folders) and on the Evaluator's independent fix, since a bug that nobody may describe is hard to discuss in review. The Reporter can't check anything about the bug itself. Reviewing "does this exercise teach the skill" falls to you, after you do it.

No change to a protected file is proposed from this observation.

## Waiting for you

Proposals (both in `documentation/backlog.md`, dated 2026-12-21, status open):

1. **A failed `make grade` should not print the hidden tests' assertions by default.** Print only the failing test names unless a flag is given, or have the brief say "grade only when done". `src/agent_lab/grade.py` is protected, so it is your decision.
2. **Planner wording:** "exits non-zero from `make` (grader exit 1)" and "3 + 3 deny rules".

Decisions and tasks:

- **(a) The canary check.** Start a Claude Code session in a throwaway `01-vague-bug` folder (set `LAB_PRACTICE_DIR` to a scratch folder), then try to read the lab's `README.md` and a file under `~/.claude/projects/<lab key>/` with Read, Grep and `cat` through Bash. Record which were refused. This item stays open in the stage TODO.
- **(b) Do exercise 01** in a later exercise session. Don't run `make grade` before you are done, and don't open `c148c3b`.
- **(c) At merge review,** review the net diff, not the start commit.
- **Answer-key approval:** you approved writing the key unread; the TODO item "approve the answer keys" waits for you to approve it as content, or to say you want to stay unspoiled.
- An uncommitted backlog proposal sits in the working tree, outside every commit, pending your answer.
