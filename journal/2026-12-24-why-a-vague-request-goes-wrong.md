---
title: "Why a vague request goes wrong: exercise 01, two runs, one result"
date: 2026-12-24
kind: build-log
authors: [planner, evaluator, claude, reporter]
summary: "What a bug request should carry, and why a very short one still worked when the ticket was in the folder."
tags: [exercises, context, claude-code]
---

**Section:** [Why a vague request goes wrong](../book/why-a-vague-request-goes-wrong.html) (new)

## What happened

**Planning.** The Planner chose an exercise session on `01-vague-bug`, with no build tasks, and filed one proposal (commit 154a001).

**Run 1, two short messages.** In a fresh folder. Claude Code read the files including `EXERCISE.md`, reproduced and explained the problem, then on the second message wrote tests, fixed it and ran them. About 60 seconds, 8 model calls, 3,825 output tokens. Evaluator: accept. `make grade` passed, 6 of 6 hidden tests; 73 practice tests pass with the change and 4 fail with only the source fix reverted; the untouched start passes its 67. In 150 random groups the two commands agreed in all 150 with the fix and disagreed in 36 without it. Lab `make check` passed (200 tests).

**Run 2, one prepared request.** New session, untouched copy. About 62 seconds, 10 model calls, 4,118 output tokens. Evaluator: accept. `make grade` passed, 6 of 6; 74 practice tests pass and 4 fail with the source fix reverted. The source change is byte-for-byte run 1's; the tests differ by one extra edge case.

All sessions used `claude-opus-5-6`. The solutions are not committed. The counts and timings come from the session transcripts, read by the main session (`reproduced-here`); the Reporter did not read them or re-run anything.

**Also.** `.idea/` was added to `.gitignore` at the human's request (31715eb). The task log entry records the two grades. New glossary terms are in `book/glossary.md`.

## What didn't work

- **The comparison showed no difference in the result.** The vague run did not fail, and the prepared one was not faster. The section says so, and offers an explanation (the ticket was in the folder, and the codebase is small and reproducible) that is an inference, not tested.
- **The comparison is weak.** One run each; the human knew the answer before run 2; the prepared request's examples were taken from the earlier sessions' answers, and its labels and final instruction were written by Claude.
- **Stage 1's acceptance item** "at least one before-and-after on the same exercise: a vague request versus a well-set-up one, with what changed" is **for you to judge**. Both requests were made on the same exercise, but what changed was the request, not the result. This log does not mark it met.
- **A first try at run 2 is not counted.** The template was sent with its blanks empty, in run 1's folder. Claude Code filled them from the ticket, said so, found the bug already fixed and changed no project files.
- **Your account is short.** It is quoted in the section as given. The question of what you would do differently has no answer yet, and the section does not supply one.
- The Evaluator suggested an optional improvement to both runs' tests, to bring them closer to the ticket.

## Process observation

The instructions for the second run changed midway and handed you a template to fill in. It was first sent with the blanks empty and in the wrong folder, so that attempt could not count and a redo was needed. One folder link and one short, complete message at a time would have avoided it. This is about how the main session hands over an exercise step; no file change is proposed.

## Waiting for you

- **The merge** of `session/2026-12-24-why-a-vague-request-goes-wrong`.
- Nothing on the proposal "The Reporter's exercise rule should repeat 'never name the planted bug'" (2026-12-24): you approved it in this session, and it is applied to `.claude/agents/reporter.md`.
- **Still open:** "A failed `make grade` should not print the hidden tests' assertions by default" (2026-12-21). Neither run failed, so there is no new evidence for it.
- **Review exercise 01's answer key** now that both runs are done. This is part of the open Stage 0 item on approving the keys.
- **Unblocked, for a later session:** cutting "The practice project" section to 3,000 words.
