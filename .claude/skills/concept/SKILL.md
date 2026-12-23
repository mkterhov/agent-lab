---
name: concept
description: Capture a durable AI-engineering concept explored in an Agent Lab session (the agent loop, context management, subagents, hooks, prompt caching, LLM-as-judge, prompt injection) as a book section or an addition to one. Use when the human asks to write up, record or explain a concept, or at handoff after one was explored.
---

# Concept into the book

Concepts are mechanisms that don't go stale ("how prompt caching works"). Dated recommendations ("use X for Y as of today") belong in `documentation/practices/` instead.

1. Read `book/outline.md` and list `book/`. Extend the section that covers the idea when there is one; add a new section only when none fits, and add it to the outline.
2. Use the established name for the concept. Filename: lowercase kebab-case `.md`.
3. Follow the section pattern in `AGENTS.md` (the question, where it fits, explanation, callouts, homework, check yourself, evidence), and in the explanation give:
   - a bold one-sentence definition, its closest software engineering analogy and where that breaks (skip it when none fits), then how it shows up in this lab: in Claude Code, the practice project or the dev agents;
   - the mechanism through a concrete example (request and response shapes, a loop trace, token counts);
   - links to the relevant code, test, eval run, session or experiment, and the command to reproduce;
   - **expected** and **observed** results labelled separately, with dates for observations. Never claim an observation that was not made;
   - primary sources, dated.
4. Add new terms to `book/glossary.md`, with the analogy, in the form given in `.claude/agents/reporter.md`. Mention the section in the session log.
