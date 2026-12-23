---
title: "The practice project: exercise 03, a refactor with a trap"
date: 2026-12-23
kind: build-log
authors: [reporter]
summary: "The reader can now start exercise 03 (batch expenses), and sees measured why a refactor that passes every visible test is weak evidence, without being told what the trap is."
tags: [practice-project, exercises, grading, refactor]
---

**Section:** [What is the practice project, and how do I start an exercise?](../book/the-practice-project.html) (revised)

## What happened

**Task 1, build exercise 03 (accepted, commit `bb6fc83`).** The exercise is `03-batch-expenses`, a refactor: `Store.add_expenses(group, expenses)` all or nothing, with `add_expense` delegating to it. Its `start` file is `82a7a1a`, which is `main` at the time, so no new start commit. With a scratch key the Evaluator re-ran everything in fresh folders: `make exercise` exit 0 with the expected folder (6 deny rules, one commit, no start hash); the start state "not passed, 5 of 15" (grader exit 1); the reference patch "passed, 15 of 15"; the trap patch: practice tests 70 passed, "not passed, 12 of 15". `make practice-test` 67 passed, `make check` 200 passed. A mutant in which `add_expenses` loops over the old `add_expense` is caught (9 of 15). What this does not show: that the brief makes a good exercise for the human, who hasn't done it.

**The key (commit `584acb9`).** After the human approved writing it unread, the orchestrator wrote the hidden tests and both patches into `evals/` verbatim; sha256 matched the Builder's files. I did not read them, and the diff I was given excludes `evals/`.

**Task 2, first real grade (accepted, no commit).** Start "not passed, 5 of 15" (grader 1, make 2); reference "passed, 15 of 15" with the printed diff and the folder's `git diff` identical to the patch; trap folder practice tests 70 passed, grade "not passed, 12 of 15". Every folder was byte-identical before and after each grade (sha256 listing, `.git` included, 92 entries). The Evaluator wrote its own refactor from the brief alone before opening the key: passed 15 of 15. Nothing is collected under `evals/`; `make check` 200 passed (`reproduced-here`, the Evaluator's runs; I re-ran nothing).

**The section.** A new subsection, "The third exercise: a refactor, and why green tests are weak evidence", plus homework (start the exercise; a break-it step) and two check-yourself questions. It says there is a trap and gives only the counts. The glossary gained three terms. The TODO ticks exercises 02 and 03; the human-task item for the answer keys stays open.

## What didn't work

- **Nothing was rejected,** but the spoiler rule made the section harder to write than the evidence was to gather. The interesting part (why the trap passes) can't be taught here at all; it will be taught by the exercise session, from what the human actually does.
- **A failing grade prints the hidden tests' tracebacks,** which would spoil this exercise most. Both agents noticed. It relates to the open proposal "A failed `make grade` should not print the hidden tests' assertions".
- **The unanchored ruff exclude is still open:** `make check` doesn't lint the answer keys, so exercise 03's key is covered only by the Builder's by-name ruff run on the draft.
- **The canary check has still not been run.**

## Process observation

The orchestrator received the whole key in the Builder's report and held it in its own context, while the human's "written unread" rule was meant to keep the key's content out of reach. Nothing leaked in what reached me: my inputs had counts and the word "trap", nothing more. But the protection depended on the orchestrator's care, not on structure. What helped was that I was given an explicit spoiler rule with what I could and couldn't say, and the diff file excluded `evals/` by construction, so I could not have read the key by accident. Structure beats care: the same cut, applied to the Builder's report (a safe part and a key part), would make the rule hold for the orchestrator too. This is not a proposal to change a protected file, so none is made; it is a note for the next exercise session.

## Waiting for you

- Run the canary check (an interactive Claude Code session in an exercise folder), then do exercise 03: `make exercise NAME=03-batch-expenses`. Run `make grade` once, when done.
- Decide the open proposals: "`make check` doesn't lint the answer keys", "A failed `make grade` should not print the hidden tests' assertions", and the new "A `make` target for the practice tests inside an exercise folder" (all in `documentation/backlog.md`).
- Approve the answer keys under `evals/datasets/practice/` (the human task in `documentation/stages/stage-00-todo.md`), which stays open.
- Approve the merge of `session/2026-12-23-practice-project-exercise-03`.
