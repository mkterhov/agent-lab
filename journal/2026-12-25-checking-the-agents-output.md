---
title: "Checking what the agent did: exercise 03, accepted on the summary and passed"
date: 2026-12-25
kind: build-log
authors: [planner, evaluator, claude, reporter]
summary: "What a passing test run does and doesn't tell you, how to read a diff against its ticket, and how to form a verdict before seeing the grade."
tags: [exercises, review, claude-code]
---

**Section:** [Checking what the agent did](../book/checking-the-agents-output.html) (new)

## What happened

**Planning.** An exercise session on `03-batch-expenses`, with no build tasks.

**The handover.** The folder was ready, and you did not know what to do with it: "can you give context for the ticket, like i have no clue what to do what the task is. llike i am an actor without script". The main session then explained the app, the problem and your role, gave two example requests and a way to review.

**The exercise.** Your first two requests were the main session's examples, word for word. Claude Code reported 75 tests passing (67 existing, 8 new). You then asked for the changes to be explained, and "any potential issues", which surfaced a weakness outside the ticket's wording: input that can only be read once (a Python generator) was silently saved as nothing. You had it fixed (76 passing), asked about two processes adding the same expense, discussed duplicates, and had a second ticket written and built as a separate import command (114 passing). These counts are Claude Code's, read from the exercise transcript by the main session at your request; the Reporter did not read the transcript or run anything. Model calls and tokens were not recorded.

**Verdict.** Accept. The history: the "Accept it" button was offered and pressed before the exercise, when the folder was unchanged, so it was not recorded then; you pressed "Not done yet". Your account afterwards did not repeat "accept". The main session said it would record accept and that you could correct it; no correction so far. Your account came before any grade was run. On what you checked, in your words: "rely on Claude Code's summary". Asked what went wrong or surprised you: "nothing". No correction of the change was requested as part of the verdict.

**Grade and evaluation**, all on 2026-12-25 (`reproduced-here`):

- `make grade NAME=03-batch-expenses`: exit 0, 15 of 15 hidden tests passed. The unsolved start, run by the main session: not passed, 5 of 15.
- The Evaluator: verdict accept. Every requirement of the ticket met. The original 67 tests, unchanged, passed against the new code; the full current suite had 114 passing (a scratch copy, on the host's Python 3.10, not the project's 3.14).
- Claude Code's claims that expenses are written in only one place, that a failed batch saves nothing and that the original 67 tests are unchanged were confirmed independently.
- The later import command, a second ticket you chose, did not weaken the first change.
- Not checked: whether you read the diff and can say why it is right.

The solution is not committed to the lab.

## What didn't work

- **The handover gave steps without the story.** See below.
- **The verdict was asked for too early**, so the one explicit "accept" predates the work it judges.
- **The skill was only partly practised.** You had the diff explained and asked for problems, which found something real. The accept itself rested on the summary. It matched the grade, which does not show the check was sound.
- **Two tickets share one uncommitted folder**, so their diffs are mixed.
- **The section's reading method and homework are advice.** The requirement-by-requirement review and the blind verdict were not run. The homework's break step was run once by the main session, on a scratch copy of the solved folder (Python 3.10): after rewording one error message, 4 tests failed (`reproduced-here`).
- **Checks on the lab's own files**, run by the main session: `wc -w` on the section gave 2,359 words before the last small corrections; `make site` passed; `make check` failed the first time, only on the formatting of the section's invented code example (a missing blank line). That is fixed, and the main session runs `make check` again before the commit.

## Process observation

The handover, not the exercise, was what blocked you. You had the steps and a pointer to the ticket, and no account of what the app is, what problem the ticket solves or what part you play. A plain explanation of those three unblocked you. The exercise 02 session had a related slip, a button offered before the step it confirms had happened, and it happened again today with the verdict. I propose one change to the session skill for both: "Exercise handover: tell the story first, ask for the verdict last", in `documentation/backlog.md`.

## Decided after the section was shown

- **The handover proposal is approved** ("1 ok") and applied to the session skill: the story comes first, and no verdict is asked for until you say you are done.
- **Exercises stay light.** You wrote: "light is fine i domt want work feel. maybe we can make the exercises some points not purely development but trying to explore a complex software development concpets so I am engaged and it's not just do x i check if x is fine all the time". Recorded in `documentation/backlog.md`; the format is still open.

## Waiting for you

- **The merge** of `session/2026-12-25-checking-the-agents-output`.
- **The verdict:** it is recorded as accept. Say so if that is wrong.
- **Review exercise 03's answer key**, which you can do now that the run is done.
