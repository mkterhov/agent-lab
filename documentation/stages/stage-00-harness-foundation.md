# Stage 0: Harness foundation

> **Superseded (2026-12-19).** The radar is retired; the Planner must not pick tasks from this file. Its evidence for the site builder and the harness's stop-reason handling still stands. A new first-stage TODO replaces it after the proposals in `documentation/backlog.md` are approved.

## Goal

Two things, in order:

1. **The lab runs itself.** The daily cycle works end to end: briefing, plan, build, evaluate, build log, site, approved merge.
2. **The radar's first call and first loop.** Understand exactly what happens in one model call and in one agent loop, with no framework in between. Everything later (evals, caching, subagents, MCP) builds on this.

## What gets built

The journal: `make site` renders `journal/` posts, practice notes and concept notes into a static site with an RSS feed. Bylines show whether a post was written by the human or by an agent.

The radar CLI (`make run ARGS='summarize <file>'`), which:

1. reads one article from a local fixture file;
2. asks the model for a structured `ItemSummary` (title, one-paragraph summary, topics, claim type, evidence label, "changes practice?" yes or no with a reason);
3. validates the result against a schema and handles every stop reason;
4. logs one JSON line of usage and estimated cost per call to stderr.

Then a hand-written tool loop: the model may call a `fetch_url` tool to read a link in the article.

Where the code goes:

- Generic pieces go into the reusable harness: one validated call and stop-reason handling (`lab_harness.calls`), usage and cost accounting (`lab_harness.usage`), the bounded tool loop (`lab_harness.loop`).
- Radar pieces go into `src/agent_lab/`: the `ItemSummary` schema, the prompt, the `fetch_url` tool, the CLI.

## Concepts the build logs should teach

- Messages, content blocks, stop reasons (`end_turn`, `max_tokens`, `tool_use`, `refusal`, `pause_turn`).
- Structured outputs vs "please answer in JSON".
- The agent loop: the model asks for a tool, the code runs it and sends the result back, repeat; parallel tool calls.
- Bounding a loop: iterations, tokens, time.
- Token accounting and prompt caching basics.
- Role separation and least-privilege tools for subagents (the lab's own `/day` is the example).
- What the SDK's Tool Runner, the Claude Agent SDK and Managed Agents each take off your hands.

## Out of scope for this stage

Retrieval, evals beyond unit tests, the radar running its own subagents, MCP, tracing backends, scheduling, hosting the site publicly.

## Checklist

See [stage-00-todo.md](stage-00-todo.md).
