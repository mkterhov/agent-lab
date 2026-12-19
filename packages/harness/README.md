# lab-harness

The reusable part of Agent Lab: the agent fundamentals the lab builds, packaged so other projects can use them. The lab's own dev agents will be its first users; your other projects are the next.

## Install in another project

From git, pinned to a tag or commit:

```bash
uv add "lab-harness @ git+https://github.com/<you>/agent-lab@<tag>#subdirectory=packages/harness"
```

Or from a local checkout while developing: `uv add --editable ../agent-lab/packages/harness`.

## Contract

- **No lab-specific code.** Nothing here imports `agent_lab`, reads `site.yaml`, `sources.yaml` or the journal, or assumes this repo's layout. A test enforces the import rule.
- **Small dependencies:** `anthropic` and `pydantic`. A new dependency needs a reason in the changelog.
- **Configuration is passed in**, never read from the environment inside the library (model IDs, budgets, prices).
- **Every public function is typed and tested**, and unit tests never call the API.
- **Versioned:** semantic versioning, with every change recorded in `CHANGELOG.md`. Until 1.0, minor versions may break the API, and the changelog says how to migrate.

## Planned modules, by stage

| Stage | Module | What it gives you |
|---|---|---|
| 0 | `lab_harness.calls` | One model call with schema-validated output and explicit handling of every stop reason |
| 0 | `lab_harness.usage` | Token and cost accounting per call, as structured log lines |
| 0 | `lab_harness.loop` | A bounded tool loop: iterations, time, tokens; tool errors returned to the model; parallel tool results |
| 1 | `lab_harness.evals` | Datasets, code graders, LLM-judge with agreement measurement, run records |
| 2 | `lab_harness.context` | Prompt-caching layout helpers, compaction, untrusted-content wrapping |
| 3 | `lab_harness.tools` | Tool registry, permission checks before side effects, pre- and post-tool hooks, an MCP adapter |
| 4 | `lab_harness.agents` | Orchestrator and worker subagents with least-privilege tool sets |
| 5 | `lab_harness.guards` | Prompt-injection and output checks, with the experiments that justify them |
| 6 | `lab_harness.state` | Durable run state and resumption |
| 7 | `lab_harness.tracing` | OpenTelemetry spans for model and tool calls; budgets |

Only what a stage has built and tested exists. This table is the plan, not the API.
