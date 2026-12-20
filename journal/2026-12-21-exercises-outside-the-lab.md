---
title: "The practice project: exercises move outside the lab, and a script grades them"
date: 2026-12-21
kind: build-log
authors: [reporter]
summary: "The reader can now see why an exercise runs in its own folder outside the lab, how that folder and its grader are built, and what is still unverified."
tags: [book, practice, exercises, grading, access-control, evals]
---

**Section:** [The practice project](../book/the-practice-project.md) (revised)

This is session 3 of 2026-12-20 (branch `day/2026-12-20-3`). It started at 22:33 (+0400) and ran past midnight, so the log is dated 2026-12-21; the decision it records is dated 2026-12-20.

## What happened

**The first plan was replaced.** The Planner's first plan was to harden `make exercise` and build exercise 01 inside `practice/`. Before any work started, the human asked whether answer keys could be limited to the one agent that needs them, "an exercise of limiting agent access to areas where they should not have access", and what Claude Academy and accepted practice say. The Scout researched it (read 2026-12-20): deny rules apply to the whole session, subagents included; a `PreToolUse` hook's input carries `agent_type`; Academy teaches least privilege and hooks as gates but says nothing about hiding answer keys (`vendor-claim`); OWASP LLM06:2025 says minimize permissions and enforce outside the model (`consensus`); NIST CAISI reports agents finding answers in git history (`practitioner-report`). Three designs were weighed (A script grades, B hook for the Evaluator only, C exercises outside the lab). The orchestrator recommended C plus a grading script and dropping B, because B existed only while the graded session and the grader shared a repo. The human accepted. Commit `49a06c4` records it: [the decision](../documentation/decisions/2026-12-20-exercises-run-outside-the-lab.md). Three backlog proposals were superseded or resolved by it.

**Task 1: `agent_lab.exercise` builds the exercise's own folder outside the lab** (`5568a12`, revision `88b823d`). Accepted after one revision. First verdict, revise: the JSON escaping of the lab path was untested (the mutant survived), the lab path wasn't normalized before going into deny rules (a trailing `/`, `..`, or `* ( ) [ ] ?` would make rules that match nothing), and the README claimed `make exercise` worked before Task 3 wires it. The revision also fixed two ways to lose the human's work (a failed replace deleting the old folder, `.gitignore` dropping tracked files). Re-check: 39 exercise tests, `make check` 150 passed, 8 of 8 Evaluator mutants killed. Evidence: the Evaluator's runs (`reproduced-here`); the Reporter ran nothing.

**Task 2: `agent_lab.grade`** (`896f33d`, revision `f701b0f`). Accepted after one revision. It copies the folder and the key to a temporary folder, takes the diff before any graded code runs, and runs pytest with its own config and isolation; skipped is not passed; the last line is the verdict. First verdict, revise: the criteria were met, but 10 of 15 Evaluator mutants survived on hardening the docstring claimed. Re-check, capped at 5 mutants: 42 grade tests, `make check` 192 passed, 5 of 5 killed. The Evaluator also reproduced the fake-report route: graded code read the report path from `sys.argv`, wrote a passing report, called `os._exit(0)`, and got "passed". The defense is that the forging code shows in the diff, so a grade has to be read with its diff. The section has this as a watch-out.

**Task 3 was carried over** (the Compose mount at `~/agent-lab-practice`, which the human confirmed as the folder; the Makefile wiring; safe `NAME` quoting). Right now neither command is wired to `make`; only `python -m agent_lab.exercise` and `python -m agent_lab.grade` with explicit folders work. The section says so up front.

**The section** was revised: the in-lab restore and `practice/.claude/settings.json` are gone from it; it now explains isolation versus gating, session-wide deny rules, three leaks a deny rule can't close, grading on a copy, skipped is not passed, and why the diff must be read. Nine glossary terms were added or updated. The section names no planted bug (none exists).

## What didn't work

- **The deny rules are unverified.** The canary check hasn't run, so "a session in an exercise folder can't read the lab" is a plan, not a result. Nothing in the book claims otherwise.
- **Both tasks were revised.** In both, the mutants found real gaps (untested escaping, untested hardening claims).
- **Open follow-ups:** a double failure during replace can still lose the old folder; `\` and `{}` aren't refused in the lab path (whether they are special in permission patterns is unverified); the `killpg` test depends on timing and may be flaky on a slow machine.
- **No exercise exists yet.** Exercise 01, planned for this session, moved to the next one, built on the new tools.
- **The Reporter had no shell**, so the book's homework results are expected, not observed, except where labelled as the orchestrator's or Evaluator's earlier runs.

## Process observation

The session ran about two hours by the end of Task 2, and the human asked "why so long". Evidence from git timestamps and agent durations (`reproduced-here`): each task was four cold-started agent runs; one `-k grade` run takes about 37 seconds because each test starts pytest and git, and the Evaluator ran 15 mutants for Task 2 (the Builder 13 more); the orchestrator widened Task 2 beyond the Planner's criteria, adding defence against a cheating session, which drove the revision; and the mid-session redirect took about 35 minutes. The human accepted this answer and asked to have it documented. It is the backlog proposal [Sessions run long; keep tasks to the plan and cap mutation runs](../documentation/backlog.md). It touches protected files (`.claude/skills/day/SKILL.md`, `.claude/agents/builder.md`, `.claude/agents/evaluator.md`), so it is a proposal only. The human said they have a long-term plan the session's ideas can feed.

## Waiting for you

- Approve the settings template draft for `evals/graders/practice/exercise-settings.json` (protected). Until then `make exercise` refuses to create a folder.
- The canary file, and running the canary check from a session in an exercise folder (an agent can't start that session).
- Rewording the Stage 0 TODO and stage page for exercises outside the lab (proposal in the backlog).
- Whether to protect `src/agent_lab/grade.py`.
- The "Sessions run long" proposal.
- Also open from earlier in the backlog: answer keys written unread, and the host folder mount (Task 3).
- The merge of `day/2026-12-20-3` into `main`.
