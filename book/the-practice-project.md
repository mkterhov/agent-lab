---
title: "The practice project"
piece: 0
chapter: 0
order: 3
question: "What is the practice project, and how do I start an exercise?"
as_of: 2026-12-20
revised: [2026-12-20]
authors: [reporter]
---

## The question

What is the practice project, and how do I start an exercise?

## Where it fits

This is the third and last section of the front matter. [How do I read this book?](how-to-read-this-book.html) explained the pages, and [How a session works](how-a-session-works.html) explained the machinery that writes them, including the "exercise" session type, which was marked "not run yet". This section builds the thing an exercise session runs on. Piece I comes next: every exercise in it starts from the code described here, and the dev agents of Piece II are tested against it too. No exercise exists yet, so this section describes the ground, the reset tool and the rules, not a finished exercise.

The worked example is the session that wrote this page, 2026-12-20, branch `day/2026-12-20-2`, two tasks.

## The explanation

### What it is, and why an expense splitter

The practice project lives in `practice/`. It is a small, realistic app that is **not one of your real projects**. Its job is to be the thing you practise on: later sections plant a bug, a missing feature or a trap in it, you work on it with Claude Code, and the Reporter turns what happened into a section.

The app is an expense splitter. A group of people share costs; the app records who paid what, works out what each person owes (their **balance**), and produces a **settle-up plan**, a short list of payments that brings everyone to zero. You chose it in this lab's planning on 2026-12-20.

Why this app and not, say, a to-do list? Because money has **invariants**: facts that must always be true, and that can be checked exactly. Two examples that the tests in `practice/` already check:

- The parts of a split always add up to the whole expense, to the cent.
- The balances of a group always sum to zero (what some are owed, others owe).

A planted bug in a to-do list is a matter of taste ("is this the right order?"). A planted bug here breaks a sum, and a sum is either right or wrong. That makes an exercise precise to set and precise to grade, which matters when you later build an agent that has to be graded.

The layout (from `practice/README.md`):

| File | What it does |
|---|---|
| `splitter/money.py` | integer cents: even and weighted splits that add up exactly, parsing and formatting amounts |
| `splitter/ledger.py` | `Expense`, balances per member, the settle-up plan |
| `splitter/store.py` | SQLite storage for groups, members, expenses and their shares |
| `splitter/cli.py` | the command line |
| `tests/` | pytest suite |

It uses only the Python standard library, plus pytest for tests. That is deliberate: a small codebase with no dependencies is one you can read in an evening, and an agent can read it in one go.

### The code worth reading

**Money is integer cents.** The first design decision, stated in the first lines of `money.py`:

```python
"""Money is integer cents everywhere. Floats can't represent 0.10 exactly, and
a split that loses or invents a cent is a bug someone will notice."""
```

The hard part is splitting an amount that does not divide evenly. 10.00 among three people is 3.33 each with one cent left over. The code uses the **largest remainder method**: round every part down, then hand the lost cents, one each, to the parts that lost the most:

```python
total = sum(weights)
parts = [amount_cents * w // total for w in weights]
remainders = [amount_cents * w % total for w in weights]
leftover = amount_cents - sum(parts)
by_remainder = sorted(range(len(weights)), key=lambda i: (-remainders[i], i))
for i in by_remainder[:leftover]:
    parts[i] += 1
return parts
```

(`split_by_weights` in `practice/splitter/money.py`.) The `i` in the sort key breaks ties toward the earlier member, so the result is the same every time. With equal weights every remainder is equal, so the extra cents go to the first people listed: 1000 among 3 is `[334, 333, 333]`. The Builder noted that this means the first-listed member always pays the odd cent; that is by design, and it is a fact an exercise can later build on.

**The settle-up plan is greedy.** The member who owes most pays the member who is owed most, as much as one of them needs, and this repeats:

```python
while owed and owing:
    payee = max(owed, key=lambda m: (owed[m], m))
    payer = max(owing, key=lambda m: (owing[m], m))
    cents = min(owed[payee], owing[payer])
    plan.append(Transfer(payer, payee, cents))
```

(From `settle_up` in `practice/splitter/ledger.py`, first lines of the loop.) Each round clears at least one person, so the plan has at most one fewer transfer than there are members. It is not always the fewest possible transfers; the docstring says so. Finding the true minimum is a harder problem, and an honest limitation is more useful in a practice project than a hidden one.

**An expense is saved all or nothing.** In `store.py`, the expense row and all its share rows go in one database transaction (`with self.conn:`), and foreign keys are switched on so a share cannot point at a member that does not exist. The CLI turns the errors it expects into `error: <message>` and exit code 1 instead of a traceback.

### How to run its tests

```bash
make practice-test
```

The `Makefile` runs `pytest` from inside `practice/`. A file `practice/pytest.ini` there makes `practice/` the **rootdir** (the folder pytest treats as the project's top), so the lab's pytest settings in the root `pyproject.toml` do not apply:

```make
practice-test:
	$(RUN) bash -c 'cd practice && uv run pytest $(ARGS)'
```

### Why it is walled off from the lab

The practice project must look like an ordinary small app to a Claude Code session started inside it. If it imported the lab's code, or if the lab's linter and test run mixed with it, three things would go wrong: an exercise would depend on the lab's internals; later exercises plant messy code on purpose and the lab's lint gate would fail on it; and a failing practice test could be mistaken for a broken lab. So the wall has four parts:

| Wall | Where it is enforced |
|---|---|
| no file in `practice/` imports `agent_lab` or `lab_harness` | `tests/test_practice_boundary.py` reads every file with `ast` (Python's parser) and lists the imports |
| the lab's test run does not collect practice tests | the same test reads `testpaths` from `pyproject.toml` and checks none starts with `practice` |
| the lab's linter skips it | `extend-exclude = ["practice"]` under `[tool.ruff]` |
| the lab's type checker never looks at it | mypy's file list never included `practice/` (nothing to change) |

> [!note]
> The import check parses the source instead of searching for the words `agent_lab` or `lab_harness`. A text search would flag a comment or a string; reading the parsed `import` statements flags only real imports. The same trick would suit any "module A must not depend on module B" rule in your own projects.

### Starting an exercise, and resetting it

An exercise is a folder `practice/exercises/<nn-slug>/`, for example `01-vague-bug`, with two files:

```
practice/exercises/<nn-slug>/
  README.md   the brief: what to do, and what done looks like
  start       one line: the commit whose practice/ tree is the starting state
```

To begin one, or to begin it again:

```bash
make exercise NAME=01-vague-bug
```

That makes everything in `practice/` byte-for-byte equal to the `practice/` tree in the commit named in `start`. In `src/agent_lab/exercise.py` the core is short: extract the commit's tree into a scratch folder first, then clear, then copy.

```python
commit = _start_commit(root, name)
practice = root / PRACTICE
with tempfile.TemporaryDirectory() as scratch:
    source = _extract_practice(root, commit, Path(scratch))
    _clear(practice)
    for entry in source.iterdir():
        if entry.name in KEPT:
            continue
        ...
```

(`restore`, abridged; `_extract_practice` runs `git archive` on the commit.) The order matters. Every check and the extraction happen before `practice/` is touched, so a bad name or a missing commit leaves your work in place.

**Why a commit, and not a stored copy of the starting app?** The module's docstring gives the reasoning. The planner and Builder weighed these options:

| Option | Why not |
|---|---|
| A snapshot folder inside `practice/` | A second copy of the code sits next to the live one. A Claude Code session doing the exercise could grep it, read it, or edit the wrong one. It can also drift from the real code. |
| A git tag | Tags are not pushed unless you push them, so a fresh clone would lose it. |
| A patch applied on a base commit | Another thing that has to be pinned, with the same problem as pinning the commit. |
| **A commit hash in `start`** (chosen) | One copy of the code on disk; stored for free; reachable because history on `main` is never rewritten. |

The price: restoring needs git (so `git` was added to the container image in the `Dockerfile`), and a **shallow clone** (one with only recent history) may not contain the commit. That case fails with `commit <hash> is not in this clone` and changes nothing.

Two folders survive a restore, because they belong to the lab and not to the exercise: `practice/exercises/` (the briefs) and `practice/.claude/` (the place the planned guardrails will live).

> [!watch-out]
> **A restore throws away everything else in `practice/`**: your edits, new files, and ignored files such as the `*.db` databases the CLI creates. Commit or copy anything you want to keep first. Committed work stays in git history, but your working folder will no longer show it. The `README` for exercises says this too.

### Where the briefs and the answer keys live

The brief (what to do, what done looks like) is in `practice/exercises/<nn-slug>/README.md`, where you and Claude Code can both read it. The **answer key** (what the planted problem is and how to grade a fix) is kept out of `practice/`, under `evals/datasets/practice/`. A session working in `practice/` should not be able to read it: an agent that can see the answer will use it, and the exercise then teaches nothing about how it copes without.

How sure is that? Not very yet. The restore tool never reads or writes `evals/` (a test enforces it, see below). The planned second layer is a Claude Code permission rule in `practice/.claude/settings.json` that denies reading the answer-key folder. Settings files are protected, so no agent can write it, and the proposal waits in `documentation/backlog.md` for you. Two things are not known: the exact path syntax that works from a session started in `practice/`, and whether a deny rule on the `Read` tool also stops a shell command like `cat`. Until you confirm both, "a session in `practice/` cannot read an answer key" is a plan, not a fact. There is no answer key yet, so nothing is exposed today.

> [!inside-claude-code]
> `permissions.deny` in a settings file is Claude Code's own mechanism for "never do this", and it is checked by the tool, not by the model's good intentions. The earlier section showed that the lab's `ask` rules matched the Edit and Write tools but not changes made through a shell command (see [How a session works](how-a-session-works.html)). A `Read` deny may have the same gap with `cat`. `as_of` 2026-12-20: check the current permissions documentation for the exact path syntax before relying on this.

### How it was tested, and what the tests could not see

A test that passes proves little unless it can fail. Both Builders and the Evaluator therefore tried **mutation testing** by hand: change the code on purpose in a small way (a "mutant") and check that a test now fails. A mutant no test catches is a **survivor**, and points at a weak test.

Two cases from this session:

- The `make exercise` Builder ran its own mutation. The test that says "a restore never reads `evals/`" passed even when the code listed `evals/`. The test made the folder unreadable with `chmod 000`, but the code walked folders with `rglob`, which skips unreadable directories silently, so the test saw nothing. The fix was an **audit hook**: `sys.addaudithook` lets a test record every file operation Python performs, so touching `evals/` is caught however it is done.
- The Evaluator ran 7 mutants against the exercise tool: 6 were killed and 1 survived. The survivor is the copy step's skip of the kept folders. The test fixture's starting commit has no `practice/exercises/` in it, so that skip is never exercised.

The Evaluator also ran a throwaway 20,000-case random check of the split and settle-up code (not committed) and found no violation of the sum invariants.

> [!question]
> **Does a mutation test belong in every test run?** Not here. Both sets of mutants were run by hand, once, as a check on the tests. Running them automatically needs a tool and takes time. What carries over is the habit: before you trust a test, break the code it guards and see whether it notices.

## Homework

**Run it** (no API calls, no cost). With Docker running, from the repository root:

```bash
make practice-test
make test ARGS='-k "exercise or practice"'
make exercise NAME=nope
```

**Observed (`reproduced-here`, the orchestrator, 2026-12-20):** `make site` and `make check` passed: ruff, format and mypy clean, 120 passed. The orchestrator did not run `make practice-test` or `make exercise NAME=nope` on the real repo after the section was written; their counts below are the Evaluator's.

**Expected (not observed by the Reporter, who has no shell):** the first command reports 67 passed. The second reports the exercise and boundary tests passing (the Evaluator counted 9 for `-k exercise`). The third fails, exit code non-zero, and prints `exercise: unknown exercise 'nope'. Exercises: none yet`. No exercise exists, so the restore itself has never run on the real repo.

**Use the app.** Inside the container (`make shell`), from `practice/`:

```bash
python -m splitter --db trip.db group create trip
python -m splitter --db trip.db member add trip ann
python -m splitter --db trip.db member add trip bob
python -m splitter --db trip.db expense add trip dinner 25.00 --paid-by ann
python -m splitter --db trip.db balances trip
python -m splitter --db trip.db settle trip
```

**Expected (worked out by hand from the code):** `ann: 12.50`, `bob: -12.50`, then `bob pays ann 12.50`. **Observed (`reproduced-here`, the orchestrator, 2026-12-20, in the container with a throwaway `/tmp/trip.db`):** every command exited 0 and the output matched. The file `practice/trip.db` is ignored by git (`practice/*.db` in `.gitignore`).

**Break it on purpose.** In `practice/splitter/money.py`, change `by_remainder[:leftover]` to `by_remainder[:leftover - 1]` and run `make practice-test`. Expected: the tests that check a split adds up fail. That is the invariant doing its job. **Observed (`reproduced-here`, the orchestrator, on a throwaway copy of `practice/`):** the tests failed, among them `test_weighted_split_adds_up_exactly`, `test_group_members_and_expenses_round_trip` and `test_expense_for_a_non_member_is_rejected_and_nothing_is_saved`. The orchestrator saw only the tail of the output, so these are examples, not a full count. Undo with `git checkout practice/splitter/money.py`. For a second break, run plain `make exercise` with no name. Expected: it fails the same way as an unknown name and lists the exercises (it ignores the `NAME` environment variable, see the next note).

> [!watch-out]
> WSL sets a shell variable `NAME` to the machine's hostname. `make` reads environment variables as its own, so a plain `make exercise` would have tried to restore an exercise named after the host. The `Makefile` therefore uses `$(origin NAME)` and takes `NAME` only when it was given on the command line. Surprises like this are why the Evaluator ran the real `make` command and not only the Python tests.

## Check yourself

1. Name two invariants of the expense splitter, and say why they make a planted bug easier to set and to grade than a bug in a to-do list.
2. Why does `make exercise` store a commit hash in `start` and not a copy of the starting code? Name one cost of the choice.
3. You have spent an hour on an exercise and want to start it again. What will `make exercise` destroy, and what should you do first?

## Evidence

- Expense splitter, commit `8b12577`: the Evaluator ran `make practice-test` (67 passed), `make check` (111 passed), confirmed the lab's run collects 0 practice tests, smoke-tested the CLI and its error paths, and ran a throwaway 20,000-case split and settle-up check with no violation (`reproduced-here`, orchestrator's report of the Evaluator's run; the Reporter did not re-run). Known gaps: `test_store.py`'s "nothing is saved" test never reaches the rollback (the missing-member check fails before any write), and the CLI's error messages for an empty group or duplicate `--among` names are confusing. The CLI has no `--weights` option, which makes it a natural feature exercise.
- `make exercise`, commit `0cc4bfc`: `make test ARGS='-k exercise'` 9 passed, `make check` 120 passed, `make practice-test` 67 passed, `make exercise NAME=nope` exits non-zero with "unknown exercise 'nope'. Exercises: none yet", and a plain `make exercise` ignores the hostname `NAME` (`reproduced-here`, same caveat). Mutants: 6 of 7 killed. Five extra safety probes passed (symlinks are unlinked, not followed; a bad `start` file and malformed names are rejected).
- Open follow-ups from that evaluation: a fixture whose start commit contains `practice/exercises/` to kill the survivor; quoting `$(NAME)` and `$(ARGS)` in the `Makefile` (an agent that passed a crafted name could inject shell commands on the host); guarding against `practice/` itself being a symlink; and the fact that a failure after the clear step leaves `practice/` partly restored until you rerun.
- Not yet observed: a restore of a real exercise (none exists), and any Claude Code session started in `practice/` that tries to read an answer key. The claim that a deny rule will stop it is a plan, not a result.
- The reasons given for choosing a commit over a snapshot, a tag or a patch are from the module's docstring and the Planner's task text: design reasoning, not measured.
