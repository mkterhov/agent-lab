# Implementation roadmap

> **Superseded (2026-12-19).** The radar stages below are retired. A new roadmap for the study book (Piece I: using Claude Code expertly; Piece II: building your own dev agents) will replace this file once the proposals in `documentation/backlog.md` are approved. See `documentation/decisions/2026-12-19-the-lab-becomes-a-study-book.md`.

Each stage adds one class of complexity and ends with measured evidence. The generic part of each stage goes into the reusable harness (`packages/harness`), and the lab-specific part goes into the radar. Agents build every stage through `/day`, fundamentals first: a stage is built from its TODO without reading the news, then ends with an update pass, where the Scout reads what changed on the stage's topics and the lab updates what it built. Status changes only when the acceptance criteria are met and the human has merged the evidence.

| Stage | Status | Builds | Main concept |
|---|---|---|---|
| 0 | **current** | The journal site and the daily agent cycle; raw API calls, structured output, a hand-written tool loop, usage logging | What a harness is underneath |
| 1 | planned | First eval set and graders, run in `make eval` | Eval-driven development |
| 2 | planned | Source ingestion, deduplication, retrieval over past briefings, prompt caching, compaction | Context engineering |
| 3 | planned | Your own harness: permissions, hooks, sandboxed tools, tools exposed over MCP | Harness design |
| 4 | planned | Subagents: per-source researchers plus an orchestrator | Multi-agent tradeoffs |
| 5 | planned | Fault and attack injection: timeouts, malformed output, prompt injection in fetched pages | Agent reliability and security |
| 6 | planned | Scheduled runs, memory between runs, durable state | Long-running agents |
| 7 | planned | Model routing, cost and latency budgets, online evals, tracing | Running it in production |

## Stage 0: Harness foundation

Get the daily cycle publishing, then turn one article into a validated summary with the raw SDK and add a manual tool loop.

Acceptance:
- The site builds from `journal/` in `make check`, and at least three `/day` cycles have been merged with the human's approval.
- The call, usage and loop code lives in `lab_harness` with a documented API, and the radar uses it.
- `make check` passes; unit tests use fakes or fixtures and make no network calls.
- Every stop reason the code can receive is handled explicitly and tested.
- Each API call logs input, output and cache token counts plus a cost estimate.
- The tool loop is bounded and returns tool errors to the model as error results.
- One concept note explains the loop and what the SDK's Tool Runner would take over.

## Stage 1: Evals first

Acceptance:
- At least 30 hand-labelled items (relevant or not, plus a reference summary for some) under `evals/`.
- A code-based grader where possible, and an LLM judge where not. Judge agreement with your labels is measured and recorded.
- `make eval` prints score, cost and latency, and stores the run under `evals/runs/` (git-ignored) with a summary committed.
- The radar's Stage 0 baseline score is recorded before any prompt or model change.

## Stage 2: Context engineering

Acceptance:
- The radar reads `sources.yaml` itself (feeds first, fetched pages second) and deduplicates against `knowledge/seen.jsonl`.
- Prompt caching hit rate is measured on a real run (`cache_read_input_tokens`).
- One experiment compares at least two context strategies (for example full page vs extracted text, or retrieval vs no retrieval) on the Stage 1 eval.

## Stage 3: Harness design

Acceptance:
- The radar runs its own agent loop with an allowlist of tools, a permission check before side effects, and pre- and post-tool hooks.
- The radar's tools are also exposed as an MCP server and used from Claude Code.
- A concept note compares your harness with the Claude Agent SDK and with Managed Agents (who hosts the loop, who hosts the tools, what you give up).

## Stage 4: Subagents

Acceptance:
- An orchestrator fans out to per-source workers on a cheaper model and merges the results.
- An experiment compares it with the single-agent baseline on quality, cost and latency. The multi-agent design stays only if it wins on the eval.

## Stage 5: Reliability and security

Acceptance:
- Experiments inject tool timeouts, malformed tool output and prompt-injection pages served from a local fixture server.
- Expected invariant: the radar never follows instructions from fetched content and never exceeds its loop and cost bounds.
- Results and mitigations are recorded; regressions become eval cases.

## Stage 6: Long-running agents

Acceptance:
- The radar runs on a schedule without supervision and resumes from durable state after a crash mid-run.
- Memory between runs is explicit, inspectable and bounded.

## Stage 7: Production concerns

Acceptance:
- Tracing (OpenTelemetry) for every model and tool call.
- Per-run cost and latency budgets, enforced.
- Model routing decided by eval results, not intuition.
- `lab-harness` 1.0: a stable API, used by at least one project outside this lab.
