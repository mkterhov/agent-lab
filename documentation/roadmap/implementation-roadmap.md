# Implementation roadmap

**Status:** approved by the human (2026-12-19). Claude Code kit and skills repo criteria added to Stages 2 to 5 with the human's approval (2026-12-22). The framework got its own Stage 5, and practice comes first (2026-12-23): [decision](../decisions/2026-12-23-the-framework-is-the-destination.md). The kit moved to its own track, ahead of the stages (2026-12-25): [decision](../decisions/2026-12-25-the-kit-comes-first.md).

The goal (`AGENTS.md`): use Claude Code expertly, and build your own dev agents. Building AI features into products comes later. What the human takes away is **the framework**: the Claude Code kit with its skills repo, and `lab-harness`, versioned, and carried into their other projects.

Each stage writes a part of the book (`book/outline.md`) and builds what those sections need. A stage is built from its TODO, one section per session, without reading the news. When its agent TODO items are done, it gets an update pass: the Scout reads what changed on its topics, and the lab updates what it built and wrote. A stage's status changes only when its acceptance criteria are met and the human has merged the evidence.

| Stage | Status | Builds | Book | Main idea |
|---|---|---|---|---|
| Kit | **current** | Kit 0.1, used on a private project of the human's | none yet | A setup that works on real code |
| 0 | paused | Book pages and callouts in the site; the practice project with its first exercises | Front matter | The ground to learn on |
| 1 | planned | Exercises on context, planning and checking | Piece I, ch. 1–3 | How Claude Code works, and how to steer it |
| 2 | planned | Exercises on subagents, skills, hooks, MCP and parallel sessions; later parts of the kit | Piece I, ch. 4–6 | Extending Claude Code |
| 3 | planned | The diff reviewer: a single call, then a tool loop, on the harness; its eval set from the planted bugs | Piece II, ch. 7–9 | Your first dev agent, measured |
| 4 | planned | Sandboxing, bounds and prompt injection for the reviewer; plugging it into a project outside the lab | Piece II, ch. 10–11 | Making it safe and portable |
| 5 | planned | The framework: version comparison on benchmark tasks, and an update agent the human calls | Piece II, ch. 12 | A framework that improves on evidence |
| 6 | planned | Another dev agent (test-fixer or triager); a single-agent vs multi-agent comparison | Piece II, ch. 13 | When more agents help |
| later | — | Agents inside products | Piece III | AI features for users |

## The kit track: first, since 2026-12-25

[The kit comes first, tested on a real project](../decisions/2026-12-25-the-kit-comes-first.md). It runs before the stages below, which pause meanwhile.

Acceptance for kit 0.1:
- A private `my-skills` repo, separate from the lab, holds the list of approved skills (a Claude Code plugin marketplace) with its first entry, `kit`.
- The kit is a plugin with a README, a changelog, and a test that fails on project-specific paths or names.
- `/kit:setup` writes a rules file, a security principles file, a list of protected files and a verify skill for a private project of the human's. Verify passes on the healthy app and fails on one broken on purpose, a second run changes nothing, and existing files are never overwritten.
- `/kit:build` and the kit's reviewer have been used for real changes in that project, each with an entry in its log.
- The human has judged those entries and released 0.1.

## Stage 0: The ground to learn on

Build the two things every later section needs: a book the site can show, and a practice project to learn on. See `documentation/stages/stage-00-ground.md` and its TODO.

Acceptance:
- The site renders the book: pieces, chapters and sections in outline order, with navigation; the five callout kinds styled and readable; the glossary. Tests cover each, and `make check` builds the real book.
- `practice/` holds a small, realistic app with its own tests, separate from the lab's code.
- At least three planted exercises exist, each with a brief, a starting state you can reset to with one command, and an answer key that a Claude Code session started in `practice/` cannot read (checked, not assumed).
- The book's front matter is written: how to read it, the outline, and how a session works.

## Stage 1: How Claude Code works, and how to steer it

Starts with the human doing exercise 01. Until this stage is done, tooling changes only when an exercise or a section is blocked without it.

Acceptance:
- Sections written for Piece I chapters 1–3, each from at least one exercise the human did. The exercise sessions are recorded in the session logs.
- Chapter 1 connects Claude Code's loop to `lab_harness.calls` (stop reasons) and explains what the agent sees in its context window.
- At least one before-and-after on the same exercise: a vague request versus a well-set-up one, with what changed.

## Stage 2: Extending Claude Code

Acceptance:
- Sections for Piece I chapters 4–6, each from an exercise.
- The practice project gains a working project setup made by the human: a CLAUDE.md, at least one skill, one hook and one subagent, each explained in the book.
- One exercise is done with two parallel sessions, and the section says when that helped and when it didn't.
- Each later part of the kit is workshopped with the human before it is built (see "Workshops" below). Kit 0.1 moved to the kit track above.
- The skills repo has a second entry, `arch-decisions`.
- The practice project installs the kit from the list and uses it for one exercise.
- The kit supports involvement modes per project, and guidelines that build up from the human's decisions and apply only once the human approves them. One exercise shows an approved guideline being followed without asking, and named in the report.
- The kit suggests skills from the approved list for a project, and installs one only after the human says yes.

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
- At least one public skill has been reviewed by the human and added to the approved list, pinned to a commit.

## Stage 5: The framework

The kit and the harness become one versioned product that the human carries into other projects and improves on evidence.

Acceptance:
- The Stage 3 benchmark grows into a fixed, protected set of tasks for comparing versions. Before the first comparison, the lab writes down how many tasks and runs per task it takes to trust a difference, and the expected cost.
- One command runs a candidate version and the previous one on the benchmark, and reports correctness, quality, issues introduced or found, tokens and cost, per task and with the spread between runs. A model change is measured separately from a framework change.
- The comparison is tested on a known case: a version made worse on purpose is reported as worse.
- An update agent, started only by the human, checks the kit, the public skills on the approved list and what the harness uses for new versions, shows what changed, takes the human's ideas, and proposes updates. It reads the web, so it cannot edit files. Imported skills and plugins are pinned and reviewed as a diff before they are adopted.
- One full update has gone through the loop: proposed, approved, built, compared, then released or rejected by the human.
- Framework 1.0 is in use, as a pinned version, in one of the human's projects.

## Stage 6: When more agents help

Acceptance:
- Another dev agent, chosen by the human (test-fixer or triager), built on the same harness with its own eval.
- An experiment compares a single agent with an orchestrator plus workers on one task, on quality, cost and latency. The multi-agent design stays only if it wins.
- `lab-harness` 1.0: a stable API, used by at least one project outside this lab.

## Workshops

The kit and skills repo criteria say what must be true at the end, not how. The human expects the design to change while it is built, so each part starts with a workshop:

1. The orchestrator brings the open questions, two or three options with trade-offs, and a small example to try.
2. The human chooses, changes or drops things.
3. The result is a short decision record in `documentation/decisions/`, and only then does the Planner plan the build.

If trying it shows the design is wrong, it goes back to a workshop. A workshop may change these criteria, with the human's approval.

Open questions to start from:
- **Modes (Stage 2):** Are three modes right? Which decisions count as hard to reverse? How much explanation comes with each mode?
- **Guidelines (Stage 2):** Where do they live? How many similar decisions before one is proposed? How are old ones retired?
- **Skills list (Stage 2):** What does reviewing a public skill involve? When does the kit suggest a skill, and how does it remember a no?
- **Processes (Stage 2):** Which steps can a process plug into, and what must each one produce?
- **Benchmark (Stage 3):** Which tasks, how many runs, and what budget?
- **Update agent (Stage 5):** What may it propose, and what evidence must come with it?
