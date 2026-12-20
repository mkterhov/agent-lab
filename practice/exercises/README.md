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
fix) is kept out of this folder, under `evals/datasets/practice/`, so a session
working in `practice/` can't read it.

## Starting an exercise

From the repository root:

```bash
make exercise NAME=01-vague-bug
```

This makes everything in `practice/` byte-identical to the `start` commit's
`practice/` tree, apart from two folders it leaves as they are: this one
(`exercises/`) and `practice/.claude/`. It reads only git objects, and it changes
nothing outside `practice/`. An unknown name fails and lists the exercises that
exist.

**Watch out: a restore throws away all other changes in `practice/`**,
committed or not: edits, new files, and ignored files such as `*.db`. Commit or
copy anything you want to keep first. Committed work stays in git history, but
the working tree no longer shows it.

## Adding an exercise

Commit the starting state of `practice/` first, then add the folder with the
brief and that commit's hash in `start`. History on `main` is never rewritten,
so the commit stays reachable. A shallow clone may not have it, and then the
restore fails before touching anything.
