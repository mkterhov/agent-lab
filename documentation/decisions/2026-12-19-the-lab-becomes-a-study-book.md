# The lab becomes a study book

- **Date:** 2026-12-19
- **Status:** proposed (the direction is the human's; each change to a protected file waits for their approval)
- **Source:** the human's note [What I want from the lab](../../journal/2026-12-19-what-i-want-from-the-lab.md), from a session on 2026-12-19.

## Context

Changes to the process so far have been patches on patches: a walkthrough in the build log, then a Study section, then a big-picture section. Each one answered a single complaint ("I didn't see what changed", "I don't see how it fits"). The underlying need was never written down. The human has now written it down.

## What the human wants

1. **Goals:** build agents at work, understand how tools like Claude Code work inside, and direct teams of agents.
2. **The lasting product is a reusable harness** that can be plugged into the human's other projects. The radar is the real-world project that proves it, and it is still useful in its own right.
3. **Learning is a study organized by topic**, in the format of *Operating Systems: Three Easy Pieces* (OSTEP): study notes to come back to, not a chronological log. A confusing point gets its own subtopic.
4. **Mostly agents build.** The human is the architect and guide of the agents' process, and learning how to build agent systems that improve themselves under human steering is itself a goal.
5. **Pace:** each session writes one section; several sessions can run on the same day.
6. **Reading aids:** colored callout boxes, as in textbooks, to draw attention, and question points ("Why have evals?") that a section answers.

## Decision

The engineering roadmap (stages 0 to 7) stays as the build order. The following changes:

### 1. The book is the main product on the site

The journal's center becomes a book under `book/` (proposed location), organized into pieces, chapters and sections. The daily build log shrinks to a short changelog. Posts are still a log and are never rewritten. Book sections are living study notes: they are revised as the lab learns, and each revision is recorded in the changelog.

First draft of the outline:

| Piece | Chapters (roughly) | Stages |
|---|---|---|
| I. One agent | a raw call, stop reasons, structured output, the tool loop, usage and cost, context and caching | 0, 2 |
| II. Trusting it | evals, graders and judges, guards, failures, prompt injection | 1, 5 |
| III. Many agents and the system around them | harness design (permissions, hooks, MCP), subagents, long-running agents, production, and this lab's own process as a case study of a self-improving agent team | 3, 4, 6, 7 |

### 2. Every section follows one pattern

- **The crux:** the single question the section answers, written as a question point ("Why have evals?").
- **The explanation**, built from the harness code the agents actually wrote, so the code is the teaching material. Technical terms are kept, each paired with a plain explanation (as already approved for build logs).
- **Callouts** (colored boxes): *Note*, *Watch out*, *Inside Claude Code* (how the real tool handles the same problem), *Question*, and *Your note* (the human's, from `/note`).
- **Homework:** `make` commands to run, watch something happen, and then break on purpose.
- **Evidence:** links to the tests and commits behind each claim, with the existing evidence labels.

### 3. One session writes one section

A `/day` run builds the tasks for one section and writes that section. The human can run several in a day. The cap of 3 build tasks per run stays.

### 4. `/ask` for what the human doesn't understand

A new skill, `/ask <question>`, records the question, and the Planner treats it as top priority. The next session either answers it as a new subsection or adds a *Question* callout to the section it belongs to. `/note` gains an option to attach the note to a section as a *Your note* callout.

### 5. The human's architect role is explicit

Every session ends with one observation about the process and, when it's warranted, a proposal for the human to approve or reject. These records become the material for the Piece III chapter about this lab.

### 6. Plug-and-play is checked at the end of each piece

At the end of each piece, the harness must install into a small project outside the lab and work there. Today this check only appears in Stage 7.

## What this does not change

- Role separation, protected files, approval before merge, and the evidence and freshness rules.
- The roadmap's stages and their acceptance criteria. The outline above maps onto them; it doesn't reorder them.
- The radar stays as the vehicle.

## Work this needs

Protected files (proposals in `documentation/backlog.md`, each waiting for the human): `AGENTS.md`, `.claude/skills/day/SKILL.md`, `.claude/skills/note/SKILL.md`, a new `.claude/skills/ask/SKILL.md`, `.claude/agents/planner.md`, `.claude/agents/reporter.md`.

Build tasks, done through `/day` like any other work: site builder support for the book (pieces, chapters, sections, navigation) and for callout boxes; moving the existing concept note and build-log material into the first sections; a roadmap and stage-0 TODO update.
