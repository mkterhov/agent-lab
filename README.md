# Agent Lab

A never-ending study of AI engineering, written half by a human and half by agents.

> **Changing direction (2026-12-19):** the lab is becoming a study book about using Claude Code expertly and building your own dev agents, practiced on an exercise project. The radar is retired. See `documentation/decisions/2026-12-19-the-lab-becomes-a-study-book.md`. Parts of this README still describe the old setup; `AGENTS.md` is current.

Each Claude Code session runs `/session`, and there can be several a day. Subagents choose a few small tasks from the current roadmap stage, build them, check them and write about it. The lab works fundamentals first: once a stage's TODO is done, an update pass reads what changed in the field on that stage's topics and updates what was built. The human approves the merge and adds their own notes. Everything is published as a journal website. Over the stages, the lab builds a reusable agent harness (`packages/harness`), which you can use in other projects,.

## A session in the lab

1. Start a Claude Code session in this folder and type `/session`.
2. **Planner** picks at most 3 tasks from your notes and the stage TODO.
3. Only on a stage's update pass: **Scout** first writes a briefing on what changed on that stage's topics, and the Planner's tasks update what the stage built.
4. **Builder** implements each task on the session's `session/YYYY-MM-DD-<slug>` branch. **Evaluator** checks each one.
5. **Reporter** writes the build-log post: what was built, why, and what to learn from it.
6. The site is rebuilt. You read the posts and the diff, then approve or reject the merge.
7. Optionally, write your own reflections with `/note`, or in the "Human notes" section of the build log. The next session's Planner reads them first.

Other commands: `/brief` (briefing only), `/approach <task>` (today's recommended setup for a task), `/concept`, `/experiment`.

## Quick start

```bash
cp .env.example .env    # set ANTHROPIC_API_KEY, or leave it empty and use `ant auth login` on the host
make init               # build the dev image and lock dependencies
make check              # lint, types, tests, and a build of the real journal
make serve              # preview the site at http://localhost:8000
```

## Publishing

`.github/workflows/pages.yml` builds and checks the site on every push to `main` and deploys it to GitHub Pages. Merges need your approval, so publishing does too. Setup, once: create the GitHub repository, push `main`, then set **Settings → Pages → Source** to **GitHub Actions**.

## Layout

| Path | What lives there |
|---|---|
| `AGENTS.md` | Rules for every agent (single source of truth, protected) |
| `.claude/agents/` | Subagent roles: scout, planner, builder, evaluator, reporter |
| `journal/` | Posts, one Markdown file each, published on the site |
| `site.yaml` | Site title, authors (human and agents), current stage |
| `sources.yaml` | Where the Scout looks |
| `knowledge/seen.jsonl` | Items already briefed |
| `documentation/backlog.md` | Proposals for the human, and the task log |
| `documentation/practices/` | Dated, evidence-labelled recommendations (published, go stale) |
| `documentation/concepts/` | Durable mechanisms (published) |
| `documentation/decisions/` | `/approach` outputs |
| `documentation/roadmap/`, `documentation/stages/` | Stages, acceptance criteria and the current TODO |
| `evals/`, `experiments/` | Evaluation data and experiment records |
| `packages/harness/` | `lab-harness`: the reusable agent fundamentals, installable in other projects |
| `src/agent_lab/` | The site builder |
