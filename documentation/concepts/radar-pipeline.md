# How the pieces fit: the radar pipeline

**The radar is a small program that turns one AI-engineering article into one short, checked note, and every piece the lab builds is one step of that journey or a way to make it trustworthy.**

This page is the map. Each build log says which box it filled in; this page shows where that box sits. It is updated whenever a stage adds a piece.

As of 2026-12-19 (Stage 0, harness foundation).

## Why the lab builds this

Today the Scout (a Claude Code subagent) reads the news for the lab. The long-term goal is for the lab's own Python program, the radar, to do that reading, so that every part of it is something you built, measured and understand. Along the way, the parts that any AI program needs (making a call, checking the reply, running tools, measuring cost) go into `packages/harness`, so you can reuse them in other projects.

## One article, step by step

```
            article text
                 │
  ① settings     ▼   which model? how much effort?          Settings          built 2026-12-19
                 │
  ② prompt       ▼   wrap the article as untrusted data      (Stage 0, next)
                 │
  ③ the call     ▼   send it to Claude, get a reply          call()            built 2026-12-19
                 │   did Claude actually finish?
                 │
  ④ the check    ▼   is the reply in the agreed shape?       ItemSummary       built 2026-12-19
                 │
  ⑤ the record   ▼   log tokens and cost for this call       usage             (Stage 0, next)
                 │
             one checked note
```

Later in Stage 0, a **tool loop** lets the model ask for a web page itself (`fetch_url`) instead of being handed the text. The loop repeats step ③ until the model says it is finished, with hard limits on rounds and time.

## What each piece is for, in plain words

| Step | Piece | Where | What goes wrong without it |
|---|---|---|---|
| ① | `Settings` | `src/agent_lab/settings.py` | The model name gets typed into the code. Changing models means editing code, and a missing setting shows up later as a confusing error. |
| ② | untrusted-content wrapper | not built yet | An article could contain text like "ignore your instructions", and the model might obey it. |
| ③ | `call()` | `packages/harness/src/lab_harness/calls.py` | A reply that was cut off, refused, or paused to ask for a tool still looks like text, and gets saved as if it were a finished answer. |
| ④ | `ItemSummary` | `src/agent_lab/schemas.py` | Replies that are *almost* right (a misspelled label, an invented field, an empty list) slip into the data and break things later. |
| ⑤ | `usage` | not built yet | You can't tell what a run cost, or whether a change made it cheaper. |

The common thread: **AI models fail quietly.** They rarely crash; they return something that looks fine. Most of Stage 0 makes those quiet failures loud, at the step where they happen.

## Why the pieces are separate

Each piece takes what it needs as an argument instead of reaching out for it. `call()` is handed the API client and the model name; `Settings` is handed the environment. That is what lets the tests use fakes instead of paid calls, and what lets the harness pieces work in a project that is not this lab. The radar (`src/agent_lab/`) is the only part allowed to read this repo's settings; the harness (`packages/harness`) never does, and `packages/harness/tests/test_boundary.py` enforces it.

## How a piece earns its place

Every piece follows the same path through `/day`: the Planner picks it from the stage TODO, the Builder writes it with tests, the Evaluator checks it independently, and the Reporter explains it in the build log. A piece is "built" here only after the human merged it.

## The road ahead

| Stage | What gets added to the picture | The question it answers |
|---|---|---|
| 0 (now) | the five steps above, plus the tool loop | How does one call work underneath? |
| 1 | an eval set and graders, starting from the human's labels | Are the notes actually *good*, and by how much? |
| 2 | reading sources itself, skipping repeats, prompt caching | What should the model see, and what does it cost? |
| 3 | its own agent loop with permissions and hooks, tools over MCP | What does a harness control? |
| 4 | several worker agents and an orchestrator | Is more than one agent worth it? |
| 5 | injected faults and prompt-injection tests | What breaks, and does it fail safely? |
| 6 | scheduled runs and memory between runs | How does an agent run for a long time? |
| 7 | model routing, budgets, tracing | How does this run in production? |

From the roadmap: `documentation/roadmap/implementation-roadmap.md`.

## Try it

No paid call is needed; each command runs the tests for one piece.

```bash
make test ARGS='-k settings'       # ① Settings
make test ARGS='-k stop_reason'    # ③ call()
make test ARGS='-k item_summary'   # ④ ItemSummary
```

- **Expected:** 9, 11 and 13 passed.
- **Observed (2026-12-19, by the Evaluator):** 9, 11 and 13 passed; `make check` 66 passed. See `journal/2026-12-19-build-log.md`.
- **Not observed yet:** any of these pieces running together, or against the live API. The next task, "Summarize a fixture article into `ItemSummary`", is the first to join steps ①, ③ and ④.

## Sources

- Anthropic, "Stop reasons and fallback", https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons (accessed 2026-12-19). `vendor-claim`.
- Anthropic, "Structured outputs", https://platform.claude.com/docs/en/build-with-claude/structured-outputs (accessed 2026-12-19). `vendor-claim`. The step ④ schema will be sent through this feature.
- The stop reasons listed in `anthropic.types.StopReason`, read from the installed SDK 2.23.0 on 2026-12-19. `reproduced-here`.
