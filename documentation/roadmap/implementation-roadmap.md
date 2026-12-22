# Implementation roadmap

**Status:** approved by the human (2026-12-19); Claude Code kit criteria added to Stages 2 to 5 with the human's approval (2026-12-22).

The goal (`AGENTS.md`): use Claude Code expertly, and build your own dev agents. Building AI features into products comes later.

Each stage writes a part of the book (`book/outline.md`) and builds what those sections need. A stage is built from its TODO, one section per session, without reading the news. When its agent TODO items are done, it gets an update pass: the Scout reads what changed on its topics, and the lab updates what it built and wrote. A stage's status changes only when its acceptance criteria are met and the human has merged the evidence.

| Stage | Status | Builds | Book | Main idea |
|---|---|---|---|---|
| 0 | **current** | Book pages and callouts in the site; the practice project with its first exercises | Front matter | The ground to learn on |
| 1 | planned | Exercises on context, planning and checking | Piece I, ch. 1–3 | How Claude Code works, and how to steer it |
| 2 | planned | Exercises on subagents, skills, hooks, MCP and parallel sessions | Piece I, ch. 4–6 | Extending Claude Code |
| 3 | planned | The diff reviewer: a single call, then a tool loop, on the harness; its eval set from the planted bugs | Piece II, ch. 7–9 | Your first dev agent, measured |
| 4 | planned | Sandboxing, bounds and prompt injection for the reviewer; plugging it into a project outside the lab | Piece II, ch. 10–11 | Making it safe and portable |
| 5 | planned | A second dev agent (test-fixer or triager); a single-agent vs multi-agent comparison | Piece II, ch. 12 | When more agents help |
| later | — | Agents inside products | Piece III | AI features for users |

## Stage 0: The ground to learn on

Build the two things every later section needs: a book the site can show, and a practice project to learn on. See `documentation/stages/stage-00-ground.md` and its TODO.

Acceptance:
- The site renders the book: pieces, chapters and sections in outline order, with navigation; the five callout kinds styled and readable; the glossary. Tests cover each, and `make check` builds the real book.
- `practice/` holds a small, realistic app with its own tests, separate from the lab's code.
- At least three planted exercises exist, each with a brief, a starting state you can reset to with one command, and an answer key that a Claude Code session started in `practice/` cannot read (checked, not assumed).
- The book's front matter is written: how to read it, the outline, and how a session works.

## Stage 1: How Claude Code works, and how to steer it

Acceptance:
- Sections written for Piece I chapters 1–3, each from at least one exercise the human did. The exercise sessions are recorded in the session logs.
- Chapter 1 connects Claude Code's loop to `lab_harness.calls` (stop reasons) and explains what the agent sees in its context window.
- At least one before-and-after on the same exercise: a vague request versus a well-set-up one, with what changed.

## Stage 2: Extending Claude Code

Acceptance:
- Sections for Piece I chapters 4–6, each from an exercise.
- The practice project gains a working project setup made by the human: a CLAUDE.md, at least one skill, one hook and one subagent, each explained in the book.
- One exercise is done with two parallel sessions, and the section says when that helped and when it didn't.
- Kit 0.1 exists as a plugin in `packages/claude-kit/`, holding only what both the lab and the practice project use. It has a README, a changelog, and a test that fails on lab-specific paths or names. It is installed in the practice project and used for one exercise.

## Stage 3: Your first dev agent, measured

Acceptance:
- A diff reviewer in the harness: a single call with structured output first, then a bounded tool loop that can read files. Every stop reason handled and tested with a fake client.
- Every API call logs input, output and cache tokens and an estimated cost; prices are passed in as configuration with an as-of date.
- An eval set built from the planted bugs (protected under `evals/datasets/`), a code-based grader where possible, and the human's labels on at least 20 reviews. `make eval` prints score, cost and latency.
- The single-call version's score is recorded before the tool loop is added, and the loop must beat it to stay.
- A protected benchmark runs the planted exercises with and without the kit, several runs each, and reports correctness, tokens and cost.

## Stage 4: Making it safe and portable

Acceptance:
- The reviewer runs with least privilege: an allowlist of tools, no writes, and loop, token and time bounds that are tested.
- An experiment plants prompt injection in code comments and in a diff, and the reviewer never follows it. Failures become eval cases.
- The reviewer runs in a project outside the lab, installed as a package and used from there (a CLI, a Claude Code hook or an MCP server), and the install steps are in the harness README.
- The kit is installed, pinned to a version, in a project outside the lab and used for at least one real session there. The install steps are in its README.

## Stage 5: When more agents help

Acceptance:
- A second dev agent, chosen by the human (test-fixer or triager), built on the same harness with its own eval.
- An experiment compares a single agent with an orchestrator plus workers on one task, on quality, cost and latency. The multi-agent design stays only if it wins.
- `lab-harness` 1.0: a stable API, used by at least one project outside this lab.
- An update agent, started by the human, proposes a change to the kit. The candidate is benchmarked against the previous version, and the human decides whether to release it.
