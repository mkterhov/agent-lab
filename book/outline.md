# Outline

Approved by the human (2026-12-19); the framework entries were added with their approval on 2026-12-23. The Planner picks the next unwritten section from here. A `/ask` question can add a section anywhere. Each entry is a section's question; its status is `planned` until a session writes it. Stage numbers refer to `documentation/roadmap/implementation-roadmap.md`. Chapters are numbered 1 to 13 across the whole book, not per piece, and front-matter sections use `chapter: 0` (the human, 2026-12-20).

## Front matter (Stage 0)

- How do I read this book?
- How does a session in this lab work, and who does what?
- What is the practice project, and how do I start an exercise?

## Piece I: Using Claude Code expertly

### 1. How Claude Code works (Stage 1)
- What actually happens when I type a request: the loop of model calls and tools? · planned
- What does the model see, and what is the context window? · planned
- Why does a reply stop, and what does Claude Code do about it? (stop reasons, with `lab_harness.calls`) · planned

### 2. Giving it the right context (Stage 1, exercise 01)
- Why did a vague request go wrong, and what context would have fixed it? · planned
- What belongs in CLAUDE.md, and what doesn't? · planned

### 3. Planning and checking (Stage 1, exercises 02 and 03)
- How do I split a feature into steps an agent can finish? · planned
- The tests passed. Why was the change still wrong? · planned
- How do I review an agent's diff quickly and well? · planned

### 4. Teaching it your ways: skills and subagents (Stage 2)
- When is a skill better than a line in CLAUDE.md? · planned
- What is a subagent for, and what does it cost? · planned

### 5. Guardrails: permissions and hooks (Stage 2)
- What can Claude Code do without asking me, and how do I change that? · planned
- What is a hook really doing? · planned

### 6. Reaching further: MCP and parallel sessions (Stage 2)
- What is MCP, and when do I need a server? · planned
- When do parallel sessions help, and when do they get in each other's way? · planned
- Which parts of my setup are worth carrying to another project, and how do I package them? · planned

## Piece II: Building your own dev agents

### 7. A reviewer in one call (Stage 3)
- What is the simplest agent that reviews a diff? · planned
- Why structured output, and what happens when the model doesn't follow it? · planned

### 8. Why have evals? (Stage 3)
- How do I know my reviewer is any good? · planned
- Code graders, LLM judges, and my own labels: which, and when? · planned

### 9. Giving it tools: the loop (Stage 3)
- How does a tool loop work, written by hand? · planned
- What does a run cost, and where do the tokens go? · planned
- Did the loop beat the single call? · planned

### 10. Making it safe (Stage 4)
- What should a dev agent be allowed to do? · planned
- Can a code comment hijack my reviewer? · planned

### 11. Taking it home (Stage 4)
- How do I plug the reviewer into another project? · planned

### 12. The framework (Stage 5)
- Is the new version of my framework better than the old one? · planned
- How do I let an agent suggest updates without letting it change its own rules? · planned

### 13. More than one agent (Stage 6)
- When does an orchestrator with workers beat a single agent? · planned

## Piece III: Agents in products (later)

Not outlined yet.

## Appendices

- Glossary (`book/glossary.md`)
