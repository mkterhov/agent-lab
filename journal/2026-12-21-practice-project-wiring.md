---
title: "The practice project: wiring it to make, and drafting the deny rules"
date: 2026-12-21
kind: build-log
authors: [reporter]
summary: "The reader can now see how a containerized make target reaches a folder outside the repo, how a make variable becomes shell injection and how it is closed, and what the draft deny rules look like."
tags: [practice-project, docker, make, security, settings]
---

**Section:** [The practice project](../book/the-practice-project.html) (revised; its second revision on 2026-12-21, so the `revised` list holds the date once)

## What happened

**Task 1, wire `make exercise` and `make grade` (b7414c8, accepted).** Compose mounts `${LAB_PRACTICE_DIR:-${HOME}/agent-lab-practice}` at `/exercises`; the `Makefile` creates that host folder before every `docker compose run`, passes the lab's host path as `--lab-dir`, and passes `NAME` only through an environment variable used in double quotes after `--`. The Evaluator re-ran everything: `make exercise NAME=nope` exit 2; `make grade NAME=nope` exit 2; 16 `NAME` payloads and 4 `ARGS` payloads, no marker file; a bare `make exercise` ignores the shell's `NAME`; `make test ARGS='-k exercise'` 43 passed; `-k "exercise or grade"` 81 passed; `make check` 192 passed; 5 of 5 `Makefile` mutants killed. What this doesn't show: a folder made by `make exercise` or a real grade, because no exercise exists and the settings template isn't written.

**Task 2, draft the settings template (7cd13e9, revision 077b50b, accepted after one revision).** The draft is in the backlog proposal "Settings template for exercise folders", not in `evals/`. Six deny rules: Read, Edit and Write of `/{{LAB_DIR}}/**` and of the lab's transcript folder. The Evaluator filled it on a scratch copy in the container: valid JSON, six rules, `Read(//home/<you>/projects/agent-lab/**)`, no placeholder left, no `///`; `evals/` untouched. Not verified: whether the rules block anything. That needs the canary check, which only you can run.

**Section revised.** Status note, a new "Wiring it to `make`" subsection, a "settings template: a draft" subsection, new homework, evidence. Glossary: bind mount, deny rule, shell injection. The Stage 0 TODO now holds the evidence for the two built `make` items, but both stay unchecked: only refusals were observed through the wired commands, never a created folder or a real grade.

## What didn't work

- The Builder's first injection test worked. `make` expanded a `$(shell touch ...)` in a command-line `NAME` itself when exporting it into the recipe, and left an empty `exercise-injected` file in the lab root. The agent could not delete it (the safety check blocked it). Fixed by `unexport NAME ARGS`. The file is still there.
- The first settings draft used `//{{LAB_DIR}}`, which fills to three slashes. The criterion copied that text from an older proposal; the code and tests expect two. Revision 077b50b fixed the draft. The older proposal text (about line 151) and the canary proposal (about line 222) still say `//{{LAB_DIR}}/**`.
- The `Makefile` guards have no automated test; only the Evaluator's manual mutants caught breakage. `_check_destination` still compares container paths, so a `LAB_PRACTICE_DIR` inside the checkout passes. Both are in the backlog as one proposal.
- Side effects of the new `test` recipe: no colour in pytest output, unmatched quotes in `ARGS` break `xargs`, and `LAB_PRACTICE_DIR` in `.env` is ignored.

## Process observation

An attack was tested for real on the real checkout. The evidence is the stray `exercise-injected` file (the Evaluator checked its timestamp stayed at 02:12, so it was not recreated), and an agent that was blocked from cleaning up after itself, so the human has a chore. The Evaluator's later runs used a marker too, but all ended with no marker. Crafted-input tests are safer in a scratch copy of the repo. This is a suggestion for the Builder's and Evaluator's briefs (protected files), so it is a proposal only; I did not add it to the backlog beyond this note.

## Waiting for you

- Delete `exercise-injected` in the lab root.
- Approve, or change, the settings template draft in `documentation/backlog.md` ("Settings template for exercise folders"). The orchestrator writes `evals/graders/practice/exercise-settings.json` only after that.
- Decide the canary proposal "The canary check can read a file that is already in the lab", including whether to add a gradeless `practice/exercises/00-canary/`.
- Decide the proposal "Test the Makefile guards, and make `_check_destination` compare host paths" (new, not protected).
- The open proposal "Sessions run long; keep tasks to the plan and cap mutation runs".
- The merge of `session/2026-12-21-practice-project-wiring`.
