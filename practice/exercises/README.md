# Exercises

Each exercise is a task on the expense splitter that you do with Claude Code.
None exists yet.

## Layout

```
practice/exercises/<nn-slug>/
  README.md   the brief: what to do, and what done looks like
  start       one line: the commit whose practice/ tree is the starting state
```

`<nn-slug>` is a two-digit number and a short kebab-case name, like
`01-vague-bug`. The answer key (what the planted problem is and how to grade a
fix) is kept out of this folder, under `evals/datasets/practice/`.

## Starting an exercise

From the repository root:

```bash
make exercise NAME=01-vague-bug
```

This creates the exercise's own folder **outside the lab checkout** (see the
decision `documentation/decisions/2026-12-20-exercises-run-outside-the-lab.md`).
You start Claude Code there, not in the lab. The folder holds:

- the `start` commit's `practice/` tree, byte for byte, without `exercises/`
  and `.claude/`;
- the brief, as `EXERCISE.md`;
- `.claude/settings.json`, filled in from the settings template
  `evals/graders/practice/exercise-settings.json`, with deny rules that keep the
  session out of the lab;
- a new git repository whose only commit is that state. Its history holds
  nothing from the lab, so `git log` and `git diff` show only your own changes.

Everything is checked before anything is written. These fail and write
nothing: an unknown name (it lists the exercises that exist), a missing
template, a start commit this clone doesn't have, and a destination inside the
lab checkout. The command reads only git objects and the brief from the lab,
and nothing under `evals/` except the template.

**Until the human approves the settings template, `make exercise` fails** and
names the missing file, so no exercise starts without its guardrails.

**Your work in an exercise folder is kept.** If the folder already exists, the
command fails and leaves it alone. Starting over (the `--replace` flag of
`python -m agent_lab.exercise`) throws the old folder away, edits and all.

## Adding an exercise

Commit the starting state of `practice/` first, then add the folder with the
brief and that commit's hash in `start`. History on `main` is never rewritten,
so the commit stays reachable. A shallow clone may not have it, and then the
command fails before writing anything.
