# The framework is the destination, and practice comes before more tooling

- **Date:** 2026-12-23
- **Status:** accepted (2026-12-23). The human approved the draft, the seven protected-file edits and the merge in session.
- **Source:** the human's notes [What I want from the lab](../../journal/2026-12-19-what-i-want-from-the-lab.md) and [The framework is the final product](../../journal/2026-12-20-the-framework-is-the-final-product.md), and a review of the lab against them on 2026-12-23.
- **Builds on:** [The lab becomes a study book](2026-12-19-the-lab-becomes-a-study-book.md). The goal, the book and the practice project stay as they are.

## Context

The review found three gaps between the notes and the lab:

1. **The final product had no stage of its own.** The human calls the framework they carry to other projects "the final product". Kit and skills repo criteria were added to Stages 2 to 5 on 2026-12-22, but comparing versions and the update agent were one criterion inside the multi-agent stage.
2. **The human had not practised yet.** Three exercises were ready and none had been done, so nothing in the book teaches Claude Code yet, and nobody knows whether the exercises teach well.
3. **The lab wrote mostly about itself.** The book held about 18,000 words, all front matter; the practice project section alone was almost 11,000.

## Decision

### 1. The framework gets its own stage

"The framework" means the two reusable parts together: the **Claude Code kit** (skills, subagents and hooks, in the private `my-skills` repo with the list of approved skills) and **`lab-harness`** (Python, for agents run through the API). It grows across the roadmap:

| Stage | What the framework gains |
|---|---|
| 2 | The skills repo and kit 0.1: the pieces that both the lab and the practice project use |
| 3 | The eval runner, and the planted exercises run with and without the kit |
| 4 | Installed in a project outside the lab and used there |
| 5 (new) | Version comparison on the benchmark, and an update agent the human calls |
| 6 (was 5) | A test of whether more agents help |

The design starts from the backlog proposals "A portable Claude Code kit" (2026-12-20, updated 2026-12-22) and "Involvement modes and pluggable engineering processes" (2026-12-22), and each part is workshopped with the human before it is built. Its rules stay: a piece is extracted only when it has a second user, existing tools are considered before anything is built, imported skills and plugins are untrusted, and only the human releases a version.

### 2. Practice comes first

Exercise 01 is the next session, after the canary check. No build session runs before it.

### 3. Tooling waits for a need

Until Stage 1 is done, a session changes the site builder, the exercise commands or the lab's process only when an exercise or a section is blocked without it. Other ideas go to the backlog.

### 4. Sections are short enough to reread

A section aims for at most 3,000 words. How something was built, tested and revised belongs in the session log, which the section links. The practice project section is cut to this length first.

## What does not change

The goal, the book's format, the role split, protected files, approval before merge, and the evidence and cost rules.

## Costs and risks

- The multi-agent stage moves one place later. The framework doesn't depend on it, and the update agent already gives the lab a second agent.
- Comparing versions costs API calls or plan usage, because each task runs several times. Stage 5 needs a stated budget before the first run.
- Three exercises are too few to show that one version is better than another. Stage 5 says how many tasks and runs a comparison needs before it is trusted.
- This decision was first drafted from a copy of `main` that lacked the 2026-12-22 changes; it was reconciled with them the same day.
- Kit and plugin details may change before Stage 2. Check the current plugin format before building.
