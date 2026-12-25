# The kit comes first, tested on a real project

- **Date:** 2026-12-25
- **Status:** proposed. The human approved the plan in the project chat (2026-12-25: "Build it as planned"); this record and the protected-file edits that go with it wait for their merge.
- **Source:** the human's messages of 2026-12-25: "i want to accelerate the kit development and do a review of what we have in todo", and "later we can continue on my more direct involvement and training but that could be a gold mine for the project to get real project testing done and analyzed".
- **Changes:** [The framework is the destination](2026-12-23-the-framework-is-the-destination.md), sections 2 and 3. The goal, the book, the role split, protected files and the evidence rules stay.

## Context

The roadmap built the kit in Stage 2 and used it outside the lab in Stage 4, with practice before both. The human now has a real, private project in an early form and wants to use the kit on it. The three Stage 0 exercises are done.

## Decision

1. **The kit is its own track and starts now.** Stages 0 and 1 pause, and the exercises continue later.
2. **That project is the kit's first outside user,** in place of the practice project. A piece still needs a second user before it grows: the lab's roles are the first, that project is the second.
3. **Kit 0.1 has four parts:** `/kit:setup`, `/kit:build`, an independent reviewer, and a hook that protects files the project lists. It lives in the private `my-skills` repo.
4. **One builder and a fresh reviewer are the default.** The lab keeps its five roles.
5. **Involvement is fixed at "balanced" for 0.1:** the agent recommends, and the human approves what is hard to undo before code is written.
6. **Moved to a later version:** switchable modes, guidelines learned from decisions, skill suggestions, `arch-decisions`, layer agents and automatic benchmark runs.
7. **Each change built with the kit is logged in the project it was built in:** request, size, review rounds, what the reviewer caught, corrections. The lab is public, so it records what was learned about the kit, never the private project's rules, results or details.

## How we will know it works

The human decides whether to release 0.1 after real changes in that project. The log should show findings the human agrees with, and few corrections. A handful of changes gives examples, not proof; the Stage 3 benchmark is still needed to compare versions.

## Costs and risks

- The book and the human's practice slow down while this runs.
- One project can bend the kit to its own needs. A test in the kit fails on project-specific names.
- The hook sees only edits made with the edit tools. The reviewer checks the diff for the rest.
