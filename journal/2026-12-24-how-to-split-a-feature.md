---
title: "How to split a feature into steps: exercise 02, planned and built in one batch"
date: 2026-12-24
kind: build-log
authors: [planner, evaluator, claude, reporter]
summary: "What to look for in a plan before any code exists, and how to split a feature into steps you can check."
tags: [exercises, planning, claude-code]
---

**Section:** [How to split a feature into steps](../book/how-to-split-a-feature.html) (new)

## What happened

**Planning.** An exercise session on `02-record-payments`, with no build tasks.

**The folder.** Before starting, you asked whether words like "exercise" should be kept from the agent. With your yes, the main session changed this folder before any Claude Code session started in it: `EXERCISE.md` became a plain `TICKET.md` (request, interface, example, done; no planning advice and no grading lines), the lab was no longer mentioned in the app's `README.md` and `pytest.ini`, and the single starting commit was remade. The reason: the brief reaches the agent whatever you type, and it told the reader to plan first, which is the skill being practised. The start state then graded "not passed, 0 of 17". `make exercise` itself is unchanged.

**The exercise.** One session, one typed request, started in plan mode. Claude Code presented a plan in about 36 seconds. You approved it unchanged. It ran the existing tests (67 passed), sent 20 edits in one batch, and after they went through ran one check (90 passed). 10 model calls; 22 uncached input, 63,993 cache write, 657,306 cache read and 13,708 output tokens; `claude-opus-5-6`. These come from the transcript, read by the main session (`reproduced-here`); the Reporter did not read it or run anything.

**Verdict.** Accept. `make grade` passed, 17 of 17. The folder's tests: 90 in the container, 67 on the starting commit, so 23 new. Seven files changed, all in scope, no existing test removed or weakened. The new tests failed for each of six deliberate breakages. The solution is not committed.

## What didn't work

- **The skill was not practised in full.** The work was planned and not split. The plan had no stopping points; the main session pointed this out and offered a message that would split the build, and you chose to let it finish. A step-by-step run is left for later, at your choice. The section claims no benefit from splitting.
- **The ticket's error rule is not fully met.** For `payment add`, the amount `-abc` gives a usage message and exits 2, and a 20-digit amount crashes with a traceback. Neither records a payment. `expense add` on the starting code does the same, and the plan said both were out of scope.
- **The approvals were tedious**, in your words "maybe too tedious". Twenty edits waited for them.
- **The advice on splitting is untested.** It is labelled as advice in the section, as is the illustrated split and the homework.

## Process observation

You were asked to confirm a setup step that had not happened. You answered "Folder is ready" when the folder did not exist, and the main session then ran `make exercise` itself. The session had offered a "Folder is ready" button before the command had been run; that is the likely cause, not a confirmed one. A better handover: the main session runs setup commands it can run itself, or checks that the result exists before going on. No file change is proposed.

## Waiting for you

- **The merge** of `session/2026-12-24-how-to-split-a-feature`.
- **Three proposals** added to `documentation/backlog.md` today:
  - "Exercise folders shouldn't tell the agent it is in an exercise"
  - "A feature pipeline that sizes the work, splits it by layer, reviews it and tests it"
  - "Record tokens, price and task size for each run now, and start benchmark runs automatically"
- **Review exercise 02's answer key**, which you can do now that the run is done.
- **A step-by-step run of exercise 02**, whenever you want it. The section's homework describes it.
