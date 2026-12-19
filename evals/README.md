# Evals

Starts in Stage 1. Layout:

- `datasets/<name>.jsonl`: inputs with labels or reference answers. Record where each item came from.
- `graders/`: code-based graders first; LLM judges only where code can't grade, with measured agreement against your labels.
- `runs/`: raw run output (git-ignored).
- `results.md`: one line per run worth keeping: date, commit, dataset, model and effort, score, cost, latency, note.
