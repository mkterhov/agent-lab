# How the pieces fit: the radar pipeline

**The radar is a small program that turns one AI-engineering article into one short, checked note, and every piece the lab builds is one step of that journey or a way to make it trustworthy.**

This page is the map. Each build log says which box it filled in; this page shows where that box sits. It is updated whenever a stage adds a piece. Technical terms are kept, because they are the names you will search for and meet in docs and code, and each is explained in plain words; the glossary at the end collects them.

As of 2026-12-19 (Stage 0, harness foundation).

## Why the lab builds this

Today the Scout (a Claude Code subagent) reads the news for the lab. The long-term goal is for the lab's own Python program, the radar, to do that reading, so that every part of it is something you built, measured and understand. Along the way, the parts that any AI program needs (making a call, checking the reply, running tools, measuring cost) go into `packages/harness`, so you can reuse them in other projects.

## One article, step by step

```
            article text
                 │
  ① configuration  ▼  which model? how much effort?           Settings          built 2026-12-19
                   │
  ② prompt         ▼  wrap the article as untrusted data       (Stage 0, next)
                   │
  ③ API call       ▼  send it to the Messages API, get a reply call()            built 2026-12-19
                   │  check stop_reason: did Claude finish?
                   │
  ④ validation     ▼  does the reply match the schema?         ItemSummary       built 2026-12-19
                   │
  ⑤ observability  ▼  log tokens and cost for this call        usage             (Stage 0, next)
                   │
             one validated ItemSummary
```

Later in Stage 0, a **tool loop** (the core of what is usually called an *agent*) lets the model ask for a web page itself through *tool use* (`fetch_url`) instead of being handed the text. The loop repeats step ③ until the model's `stop_reason` says it is finished, with hard limits on iterations and wall-clock time so it can't run forever.

## What each piece is for, in plain words

| Step | Piece | Concept | Where | What goes wrong without it |
|---|---|---|---|---|
| ① | `Settings` | configuration from environment variables, fail fast | `src/agent_lab/settings.py` | The model ID gets hard-coded. Changing models means editing code, and a missing setting shows up later as a confusing error. |
| ② | untrusted-content wrapper | prompt-injection defence | not built yet | An article could contain text like "ignore your instructions", and the model might obey it. |
| ③ | `call()` | stop-reason handling | `packages/harness/src/lab_harness/calls.py` | A reply that was truncated (`max_tokens`), refused (`refusal`) or paused for a tool (`tool_use`) still looks like text, and gets saved as if it were a finished answer. |
| ④ | `ItemSummary` | schema validation (pydantic), structured outputs | `src/agent_lab/schemas.py` | Replies that are *almost* right (a misspelled label, an invented field, an empty list) slip into the data and break things later. |
| ⑤ | `usage` | observability, token accounting | not built yet | You can't tell what a run cost, or whether a change made it cheaper. |

The common thread: **AI models fail quietly.** They rarely crash; they return something that looks fine. Most of Stage 0 makes those quiet failures loud, at the step where they happen. Engineers call this *failing fast*, and *validating at the boundary*: check data once, where it enters your program, so the rest of the code can trust it.

## Why the pieces are separate

Each piece takes what it needs as an argument instead of reaching out for it. This is **dependency injection**. `call()` is handed the API client and the model name; `Settings` is handed the environment. That is what lets the tests use a *fake* (a stand-in object that behaves like the real client) instead of paid calls, and what lets the harness pieces work in a project that is not this lab. The radar (`src/agent_lab/`) is the only part allowed to read this repo's settings; the harness (`packages/harness`) never does, and `packages/harness/tests/test_boundary.py` enforces it.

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

## Glossary

Terms in the order you meet them. Each build log adds the new ones here.

| Term | In plain words | Where it appears here |
|---|---|---|
| **harness** | The code around a model call that makes it usable: sending requests, checking replies, running tools, enforcing limits, counting cost. | `packages/harness` (`lab_harness`) |
| **Messages API** | Anthropic's HTTP endpoint: you send a list of messages, you get one reply message back. | step ③ |
| **SDK** | The official library (here `anthropic` for Python) that wraps the API in functions and types. | `call()` uses its types |
| **environment variable** | A named setting the operating system hands to a program, such as `LAB_MODEL`; read from `.env` here. | `Settings` |
| **fail fast** | Stop with a clear error at the first sign of a problem, instead of carrying bad data forward. | `Settings`, `call()`, `ItemSummary` |
| **stop reason** (`stop_reason`) | The field in every reply that says why the model stopped: finished (`end_turn`), ran out of tokens (`max_tokens`), wants a tool (`tool_use`), refused (`refusal`), and others. | `call()` |
| **token** | The unit models read and write in, roughly ¾ of an English word. Limits and prices are counted in tokens. | `max_tokens`, `usage` |
| **truncation** | A reply cut off because it hit the token limit. | `TruncatedResponse` |
| **schema** | A precise description of the shape data must have: which fields, which types, which values are allowed. | `ItemSummary` |
| **validation** | Checking data against a schema and rejecting what doesn't fit. | `ItemSummary` |
| **pydantic** | The Python library used to write schemas as classes and validate data against them. | `src/agent_lab/schemas.py` |
| **`Literal`** (closed set) | A type that allows only a fixed list of exact values. | `claim_type`, `evidence_label` |
| **structured outputs** | An API feature that makes the model's reply follow a JSON schema you send with the request. | next task |
| **JSON Schema** | The standard format for writing a schema as JSON; pydantic can produce one with `model_json_schema()`. | `ItemSummary` |
| **dependency injection** | Passing a piece of code the things it depends on (a client, settings) instead of letting it create or look them up itself. | `call(client, ...)`, `Settings.from_env(env)` |
| **fake** (test double) | A stand-in object that behaves like the real one in tests, so no network or money is involved. | `FakeClient` in `test_calls.py` |
| **protocol** (structural typing) | A type that says "anything with these methods fits", so a fake and the real client are interchangeable. | `Client` in `calls.py` |
| **prompt injection** | Text inside content the model reads (an article, a web page) that tries to give the model instructions. | step ②, Stage 5 |
| **tool use** | The model asking your program to run a function (such as fetching a URL) and send back the result. | tool loop |
| **agent loop** | Repeating "call the model, run the tools it asked for, send the results back" until it finishes. | tool loop, Stage 3 |
| **observability** | Recording what a system did (tokens, cost, time) so you can see and compare runs. | `usage` |
| **eval** | A repeatable test of output *quality*, scored against labelled examples. | Stage 1 |

## Sources

- Anthropic, "Stop reasons and fallback", https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons (accessed 2026-12-19). `vendor-claim`.
- Anthropic, "Structured outputs", https://platform.claude.com/docs/en/build-with-claude/structured-outputs (accessed 2026-12-19). `vendor-claim`. The step ④ schema will be sent through this feature.
- The stop reasons listed in `anthropic.types.StopReason`, read from the installed SDK 2.23.0 on 2026-12-19. `reproduced-here`.
