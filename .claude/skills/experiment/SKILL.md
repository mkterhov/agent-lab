---
name: experiment
description: Scaffold or update a reproducible Agent Lab experiment record under experiments/<name>/README.md using the 8-part experiment discipline. Use when the user plans, runs or records an experiment (prompt caching, context strategies, single vs multi-agent, prompt injection, judge agreement).
---

# Experiment record

1. Pick `experiments/<kebab-case-name>/`. Check the stage plan for what the experiment must show.
2. Create or update `README.md` with exactly these sections:

   ```markdown
   # <Experiment title>

   ## Hypothesis
   ## Healthy baseline
   <!-- model, effort, prompt version, dataset, commands, and the observed baseline -->
   ## Injected fault or workload
   <!-- exact, reproducible commands -->
   ## Expected invariant
   <!-- or the metric and the threshold that would confirm the hypothesis -->
   ## Signals to inspect
   <!-- usage logs, eval scores, transcripts, cost -->
   ## Actual result
   <!-- dated runs, raw numbers; "not yet run" until it has been -->
   ## Recovery behavior
   ## Engineering lesson or change
   ```

3. Before a run that makes more than a handful of paid API calls, state the expected call count and rough cost, and ask.
4. Keep scripts next to the README and run them through the container; add a `make` target when they will be reused.
5. Record model IDs, effort, prompt version and commit with every result. LLM output varies: repeat runs and report spread, not one number.
6. Never fill "Actual result" with expected values.
7. When an experiment finishes, publish a journal post (`kind: experiment`) that explains it for a reader and links the record.
