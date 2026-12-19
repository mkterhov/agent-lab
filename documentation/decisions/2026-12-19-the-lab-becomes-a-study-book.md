# The lab becomes a study book about AI-assisted software engineering

- **Date:** 2026-12-19
- **Status:** proposed. The direction and the cleanup are the human's, approved in session. Each change to a protected file waits for their approval (see `documentation/backlog.md`).
- **Source:** the human's note [What I want from the lab](../../journal/2026-12-19-what-i-want-from-the-lab.md), from a session on 2026-12-19.

## Context

Changes to the process so far were patches on patches: a walkthrough in the build log, then a Study section, then a big-picture section. Each answered one complaint ("I didn't see what changed", "I don't see how it fits"). The underlying goal was never written down, and the lab's project, a radar that reads AI news, didn't serve it. In this session the human worked out the goal.

## The goal

> Become a software engineer who **uses Claude Code expertly** and who **builds their own agents to automate parts of their development work**. Building AI features into products comes later.

## Decision

### 1. A practice project replaces the radar

A small but realistic app lives inside the lab (for example a web API with a database and tests). Agents build it once, then plant **exercises** in it: features to add, bugs to find, code to refactor, and traps where AI tools tend to go wrong. It is not one of the human's real projects.

It serves both halves of the goal:
- the human practices Claude Code on its exercises;
- the dev agents the lab builds are tested on it. Because the bugs were planted, the right answers are known, so evals come for free.

The radar code, its journal posts and its concept note are removed. The human said the radar history isn't needed; git keeps it.

### 2. The book is the main product on the site

The site becomes a book of study notes to come back to, in the format of *Operating Systems: Three Easy Pieces*: pieces, chapters, sections. Each section has:
- **a question point** as its crux, for example "Why have evals?";
- **an explanation** built from real code and real sessions, with technical terms paired with plain explanations;
- **colored callouts**: *Note*, *Watch out*, *Inside Claude Code*, *Question*, and *Your note* (the human's own, from `/note`);
- **homework** to run, watch and then break on purpose;
- **evidence**: links to the tests, commits and session records behind each claim.

Book sections are living study notes: they are revised, and each revision gets a short changelog entry. That changelog replaces the long daily build log.

| Piece | About | Who does the work |
|---|---|---|
| I. Using Claude Code expertly | context and CLAUDE.md, planning, subagents, skills, hooks, MCP, checking the agent's output, parallel sessions, and how it works underneath | the human does an exercise with Claude Code; the session turns what happened into a section |
| II. Building your own dev agents | a diff reviewer first, then others (test-fixer, triager): tools, the loop, evals against the planted bugs, safety, plugging them into other projects | agents build; the human designs and judges |
| III. Agents in products (later) | building AI features for users, reusing Piece II's harness | later |

### 3. One session writes one section

The human can run several sessions a day. A session builds at most 3 small tasks for one section.

### 4. `/ask` for what the human doesn't understand

`/ask <question>` records a question. The Planner puts it first, and the next session answers it as a subsection or as a *Question* callout. `/note` can attach a note to a section as a *Your note* callout.

### 5. The human's architect role is explicit

Each session ends with one observation about the process and, when it's warranted, a proposal for the human to approve or reject.

### 6. The harness stays, aimed at dev agents

`packages/harness` keeps its contract (reusable, no lab imports, minimal dependencies). Its stop-reason handling carries over unchanged. It grows with what Piece II's dev agents need, and must plug into a project outside the lab by the end of Piece II.

## What does not change

Role separation, protected files, approval before merge, the evidence and freshness rules, the cost rules, and the toolchain (Docker, `make check`, the site builder). The Scout stays to keep sections current at update passes.

## Work this needs

- **Cleanup (approved, done on this branch):** remove the radar code and tests, the radar-era posts and the radar concept note; the `radar` command and `make run`.
- **Protected files (proposals in the backlog):** `AGENTS.md`, the `day`, `note` and `concept` skills, a new `ask` skill, the Planner, Reporter and Scout agents.
- **Roadmap:** a new roadmap and first-stage TODO for Pieces I and II replace the radar stages, drafted once the proposals are approved.
- **Build tasks for the first sessions:** book pages and callouts in the site builder, then the practice project with its first exercises.
