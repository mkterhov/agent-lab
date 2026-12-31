# Exercises

Each exercise is a task on the expense splitter that you do with Claude Code.

| Exercise | Skill practised |
|---|---|
| `01-vague-bug` | giving Claude Code the right context |
| `02-record-payments` | planning and splitting the work |
| `03-batch-expenses` | checking the agent's output |

The brief is in the exercise's `README.md`; read it, not the answer key.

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

The exercise folders live on your machine in `~/agent-lab-practice/`, or in
the folder you name in the `LAB_PRACTICE_DIR` environment variable. Set it in
your shell or on the `make` command line; a value in `.env` is not used, because
the Makefile creates the folder before Docker starts (Docker would otherwise
create a missing one as root) and passes its own value on to Compose. Docker
mounts it at `/exercises` in the container; the target passes that as `--into`,
and the lab's path on your machine as `--lab-dir`. To run the tests in
the exercise's folder, the ones it came with and any you add:

```bash
make exercise-test NAME=01-vague-bug
```

These are not the hidden tests, so run them as often as you like. When you are done:

```bash
make grade NAME=01-vague-bug
```

runs the exercise's hidden tests on your folder. `NAME` is read only from the
`make` command line and reaches the command as one argument, never as shell
text, so an odd value fails as an unknown exercise and runs nothing.

It creates the exercise's own folder **outside the lab checkout** (see the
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
template, a start commit this clone doesn't have, a destination inside the
lab checkout, and a lab path that would change what the deny rules match (`..`,
`.` or `//` in it, or any of `( ) * ? [ ]`; a trailing slash is dropped). The
command reads only git objects and the brief from the lab, and nothing under
`evals/` except the template.

If the settings template is missing, the command fails and names it, so no
exercise starts without its guardrails.

**Your work in an exercise folder is kept.** If the folder already exists, the
command fails and leaves it alone. Starting over (the `--replace` flag of
`python -m agent_lab.exercise`) throws the old folder away, edits and all, but
only once the new one is ready: if moving it into place fails, the old folder
is put back.

## Adding an exercise

Commit the starting state of `practice/` first, then add the folder with the
brief and that commit's hash in `start`. History on `main` is never rewritten,
so the commit stays reachable. A shallow clone may not have it, and then the
command fails before writing anything.
