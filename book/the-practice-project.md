---
title: "The practice project"
piece: 0
chapter: 0
order: 3
question: "What is the practice project, and how do I start an exercise?"
as_of: 2026-12-21
revised: [2026-12-20, 2026-12-21]
authors: [reporter]
---

## The question

What is the practice project, and how do I start an exercise?

## Where it fits

This is the third and last section of the front matter. [How do I read this book?](how-to-read-this-book.html) explained the pages, and [How a session works](how-a-session-works.html) explained the machinery that writes them, including the "exercise" session type, which was marked "not run yet". This section builds the thing an exercise session runs on. Piece I comes next: every exercise in it starts from the code described here, and the dev agents of Piece II are tested against it too. No exercise exists yet, so this section describes the ground, the tools and the rules, not a finished exercise.

**Revised 2026-12-21.** The first version said an exercise is restored into `practice/` inside the lab. That design was dropped in session 3 of 2026-12-20 (branch `day/2026-12-20-3`; it ran past midnight, which is why this revision and its log are dated 2026-12-21). An exercise now gets its own folder outside the lab, and a script grades it. Most of this page's second half is about why, and what is and isn't built.

**Revised again 2026-12-21 (a second session that day, branch `session/2026-12-21-practice-project-wiring`).** The two tools are now wired to `make`, with a Docker mount for the outside folder, and the settings template is drafted for your review. See "Wiring it to `make`" and "The settings template: a draft".

> [!note]
> **Status in one paragraph.** `make exercise NAME=...` and `make grade NAME=...` exist and reach a folder on your machine outside the repo (`~/agent-lab-practice` by default). Only the refusals were run through them: an unknown name, and 16 crafted names that try to run shell commands. **No exercise exists, so no folder has been made by `make exercise` and nothing has been graded through `make grade`.** `make exercise` also refuses to create anything until the settings template (a protected file) is approved and written; it is a draft in `documentation/backlog.md`. Nothing here has been tried on a real Claude Code session.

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

### Where an exercise runs: outside the lab

The first design restored an exercise's starting state into `practice/`, inside this repository. Before any work on it started, you asked whether answer keys could be limited to the one agent that needs them, "an exercise of limiting agent access to areas where they should not have access", and what Claude Academy and accepted practice say. The Scout read the sources (2026-12-20). The result is the decision "Exercises run outside the lab, and a script does the grading" (`documentation/decisions/2026-12-20-exercises-run-outside-the-lab.md`). The findings:

- Deny rules in a settings file apply to the whole session, subagents included, so a rule can't let one subagent through while blocking another. A `Read(path)` rule is best-effort for the file tools and doesn't cover shell commands. A `PreToolUse` hook does receive an `agent_type`, so a hook can treat subagents differently. `vendor-claim`, from the Claude Code docs on permissions, sub-agents and hooks.
- Claude Academy teaches least privilege for subagents and hooks as approval gates, with a sandbox for what permissions can't cover. It says nothing about hiding an answer key from the agent being tested. `vendor-claim`
- OWASP LLM06:2025 "Excessive Agency": minimize each agent's permissions and enforce them outside the model. `consensus`
- NIST's CAISI reports agents under evaluation finding answers in their environment, often in git history. `practitioner-report`

Three designs were weighed:

| Design | What it does | Why or why not |
|---|---|---|
| A. A script grades; no agent reads the key | the hidden tests are run by a program, and someone judges its output | kept, as the grader |
| B. A hook lets only the Evaluator read the key | a `PreToolUse` hook checks `agent_type` and allows the read for one subagent | dropped |
| C. Exercises live outside the lab | the session doing the exercise has no key, no lab history and no lab instruction files to find | chosen as the base |

**The decision was C plus A's script, and B was dropped.** B was only needed because the session doing the exercise and the session grading it shared one repository. Once they are separate, nothing needs a per-agent exception, and the lab's own agents, settings and hooks stay unchanged. The human said C is sensible, liked a mix of A and B ("access to scripts that test final solution but it still has context"), and did not want making a test fair to shape the main setup too much. The orchestrator's recommendation was C and a script; the human accepted it.

**Why isolating the environment beats gating each agent.** A gate (a deny rule, a hook) has to be right about every route to the secret. An environment that doesn't contain the secret has nothing to guard. Session-wide deny rules are enough in C for a second reason: the whole session is the one being graded, so "block everything about the lab for this entire session" is exactly what you want, and the rule that can't distinguish subagents does no harm.

**Three leaks a deny rule can't close**, and what closes each (all three were found in the planning, none observed):

1. *Git history.* In `practice/`, `git show <start>` or a plain `git diff` shows the planted change as a diff. The new exercise folder is its own git repository whose only commit is the starting state, so there is no earlier version to diff against.
2. *Parent instruction files.* Claude Code loads `CLAUDE.md` files from the folders above the one it starts in (`vendor-claim`, not checked here). In `practice/`, that means the lab's `CLAUDE.local.md` and `AGENTS.md`, which say where the answer keys live. A folder outside the lab has no such parents.
3. *Published text.* The book and the logs are on the web. The rule is that public text never names a planted bug. This page follows it: no exercise exists, and none is described.

### Making the exercise folder

`src/agent_lab/exercise.py` builds the folder. Its docstring states what goes in it:

```python
"""...
the exercise folder gets:

- the start commit's `practice/` tree, minus `exercises/` (other briefs and
  their start hashes) and `.claude/` (the lab's own settings, if any);
- the brief, as `EXERCISE.md`;
- `.claude/settings.json`, filled in from a settings template whose deny rules
  keep the session out of the lab (the template is protected, so it is passed
  in by path and never written here);
- a new git repository whose only commit is that state, so its history holds
  nothing from the lab, not even the start commit's hash.
"""
```

Two choices from earlier survive. The starting state is still named by a commit hash in the exercise's `start` file, read with `git archive` (so only git objects are read, never the working copy), and the reasons from the first version still hold: one copy of the code on disk, free to store, reachable because `main`'s history is never rewritten. A shallow clone that lacks the commit fails with `commit <hash> is not in this clone`, before anything is written.

What changed is the end of the function. After export, the new folder gets its own repository:

```python
def _commit_starting_state(folder: Path) -> None:
    _git(folder, "init", "-q", "-b", "main")
    _git(folder, "add", "-A", "--force")  # no .gitignore or global excludes drop a file
    _git(folder, *GIT_IDENTITY, *GIT_QUIET, "commit", "-q", "-m", "Starting state")
```

The `--force` is there because the first review found that a `.gitignore` in the starting state would leave tracked files out of the first commit, and the grader's diff would then show them as your changes.

**The settings go in as text, so the lab's path has to be safe.** The template holds deny rules with a placeholder for the lab's absolute path. A path with `..`, a doubled slash, or one of `( ) * ? [ ]` would quietly make a rule that matches something else, and the lab would be open with nobody noticing. So the path is refused unless it is already plain:

```python
path = lab_dir.rstrip("/")
if not path.startswith("/") or "\n" in path:
    raise ExerciseError(f"the lab's host path must be absolute, not {lab_dir!r}")
if posixpath.normpath(path) != path or path.startswith("//"):
    raise ExerciseError(
        f"the lab's host path must be plain (no '..', '.' or '//'), not {lab_dir!r}"
    )
```

(`_host_path`, abridged; a check for the rule characters follows.) The path is also escaped as JSON before it goes into the template, and the result is parsed to make sure it is still valid JSON. That escaping was untested at first: the Evaluator broke it on purpose and the tests didn't notice, which is why the task was sent back (see below).

**Your work is not thrown away by accident.** If the exercise folder already exists, the command fails and leaves it alone; `--replace` throws it away, and only once the new folder is ready. The old folder is moved aside first and moved back if the new one can't be put in place:

```python
if dest.exists() or dest.is_symlink():
    dest.rename(old)
try:
    folder.rename(dest)
except OSError as error:
    if old.exists() or old.is_symlink():
        old.rename(dest)
    raise ExerciseError(f"could not move the new folder to {dest}: {error}") from None
```

(`_move_into_place`.) A known gap: if both moves fail, the scratch folder holding the old exercise is deleted anyway. That is a follow-up, not fixed.

> [!watch-out]
> **A destination inside the lab is refused, and so is one that contains it.** If the exercise folder sat inside the checkout, the lab's `AGENTS.md` and git history would be above it again, and the whole point would be lost. The check runs before anything is written, against both the path the process sees and the host path (in Docker the two differ).

> [!inside-claude-code]
> **Deny rules, hooks, and `agent_type`.** A `permissions.deny` rule is enforced by Claude Code itself, not by the model's good intentions, but it is one setting for the whole session: you can't say "deny for the Builder, allow for the Evaluator". A `PreToolUse` hook runs a program before each tool call and receives the call's details, including which subagent made it (`agent_type`), so it can decide per agent. That is design B. It also doesn't solve the file-tool-versus-Bash gap by itself; Academy's answer for what permissions can't cover is a sandbox. Sources and the evidence label are above (`vendor-claim`). `as_of` 2026-12-21: check the current permissions and hooks documentation before relying on any of this.

**What is not known.** The decision's open point is whether a Claude Code session started in the exercise folder can still reach the lab by absolute path despite the deny rules, and whether a `Read` deny also stops `cat` in a shell. **Nobody has run that check, so the claim "an exercise session can't read the lab" is unverified.** The plan is a harmless decoy file, a canary, with one made-up line in it, read from a session in the exercise folder with the Read tool, Grep, and `cat`, recording which were refused. You run it; no agent can start a Claude Code session there. Two more things are unverified: whether `\` and `{}` have special meaning in permission patterns (the path check doesn't refuse them yet), and whether other characters become `-` in the transcript folder name `~/.claude/projects/` (the code assumes dots and underscores do).

### Wiring it to `make`

The two Python tools run in a Docker container, and the container sees only what is mounted into it. The exercise folder must live outside the repo, so the container needs a second mount. This is a **bind mount**: a folder on the host shown inside the container at a chosen path, so what the container writes lands on your disk. From `compose.yaml`:

```yaml
      # The host folder for exercise folders (`make exercise`, `make grade`).
      # The Makefile creates it first, so it is owned by you, not root.
      - ${LAB_PRACTICE_DIR:-${HOME}/agent-lab-practice}:/exercises
```

**Why the host creates the folder first.** If the source of a bind mount doesn't exist, Docker creates it, as root. You would then own nothing in your own exercise folder. So the `Makefile` runs `mkdir -p "$LAB_PRACTICE_DIR"` before every `docker compose run`, not only before `exercise` (every run mounts the folder, so every run could trigger the root-owned creation). Mutant M4 below removed that line and the folder came out owned by root.

```make
export LAB_PRACTICE_DIR := $(or $(value LAB_PRACTICE_DIR),$(HOME)/agent-lab-practice)
EXERCISES := /exercises
RUN := mkdir -p "$$LAB_PRACTICE_DIR" && $(COMPOSE) run --rm app
```

**Two paths for one folder, and two for the lab.** Inside the container the exercises are at `/exercises` and the lab is at `/app`. Outside, they are `~/agent-lab-practice` and your checkout. The deny rules go into a file that **your** Claude Code reads, and yours runs on the host, so the rules need the **host** path of the lab. The container's `/app` would match nothing. The `Makefile` therefore passes it in: `exercise: export LAB_HOST_DIR := $(CURDIR)`, then `--lab-dir "$$LAB_HOST_DIR"`. (The exercise code's own destination check, which refuses a folder inside the lab, still compares container paths. A `LAB_PRACTICE_DIR` set to a folder inside your checkout would get past it. That is a recorded follow-up, not fixed.)

**How a `make` variable becomes shell injection.** `make exercise NAME=x` pastes `$(NAME)` into the recipe's shell text. A name like `x;touch M` then ends the command and starts another. The fix keeps the value out of the shell text and passes it as an environment variable that the shell only expands inside double quotes, where `;` and `$( )` are plain characters:

```make
unexport NAME ARGS
exercise grade: export LAB_NAME := $(if $(filter command line,$(origin NAME)),$(value NAME))
...
	$(RUN) uv run python -m agent_lab.exercise --into $(EXERCISES) --lab-dir "$$LAB_HOST_DIR" -- "$$LAB_NAME"
```

Three details carry the weight. `$(value NAME)` takes the text without letting `make` expand it. `--` ends the options, so a name like `--root=/tmp` is read as a name, not a flag. And `unexport` matters because of a surprise: when `make` exports a command-line variable into the recipe's environment it expands it first, so a `$(shell touch ...)` in `NAME` ran inside `make` itself. The Builder's first test did exactly that and left an empty file named `exercise-injected` in the lab root before `unexport` was added. The agent couldn't delete it (the safety check blocked it), so you were asked to. `ARGS` for `make test` is handled the same way and split into words with `xargs`, which honours quotes but runs nothing.

> [!watch-out]
> **Testing an attack on the real checkout is an attack on the real checkout.** The injection payload really worked the first time, and the evidence of it is a stray file in the repo. Try crafted input in a scratch copy, or at least with a marker that is easy to remove.

Side effects of the new `test` recipe: pytest's output loses its colour (`-T`, no terminal), unmatched quotes in `ARGS` make `xargs` fail, and a `LAB_PRACTICE_DIR` written in `.env` is ignored (set it in your shell or on the `make` line).

**What the Evaluator observed** (`reproduced-here`, re-run by it, through Docker): `make exercise NAME=nope` exits 2 with "unknown exercise 'nope'. Exercises: none yet"; `make grade NAME=nope` exits 2 with "a name looks like 01-vague-bug"; 16 injection payloads for `NAME` across both targets (`x;touch M`, `$(touch M)`, `$$(touch M)`, backticks, quote-breaking forms, `$(shell touch M)`) all exit 2 and make no marker; 4 payloads for `ARGS`, no marker; a bare `make exercise` ignores the shell's `NAME`; the host folder was empty afterwards. **What that does not show:** a folder being made, or a grade being run, since no exercise exists.

> [!note]
> **The guards have no automated test.** The Evaluator broke the `Makefile` five ways and caught every one by hand: the value pasted as shell text (marker created), no `unexport` (marker created), no origin filter (it used the hostname), no `mkdir` (folder owned by root), and the old `test` recipe (marker created). Nothing in `make check` would notice any of these. A test for the `Makefile` guards is a proposal in `documentation/backlog.md`.

### The settings template: a draft

The exercise folder gets a `.claude/settings.json` from a template, and the template is a protected file (`evals/graders/**`). A protected file is not written first and reviewed after. The Builder wrote the content into the backlog proposal, as text, for you to approve; the file itself isn't written. The draft has six deny rules:

```json
{
  "permissions": {
    "deny": [
      "Read(/{{LAB_DIR}}/**)",
      "Edit(/{{LAB_DIR}}/**)",
      "Write(/{{LAB_DIR}}/**)",
      "Read(~/.claude/projects/{{LAB_PROJECT_KEY}}/**)",
      "Edit(~/.claude/projects/{{LAB_PROJECT_KEY}}/**)",
      "Write(~/.claude/projects/{{LAB_PROJECT_KEY}}/**)"
    ]
  }
}
```

A **deny rule** is a `Tool(path pattern)` string: while it is in force Claude Code refuses that tool on matching paths. As I remember the Claude Code documentation (`vendor-claim`, not checked in this session), a path starting with `//` is an absolute filesystem path, one `/` is relative to the settings file's folder, and `~/` is your home. That is why the template says `/{{LAB_DIR}}`: the placeholder is filled with the lab's path **including** its leading slash, so it becomes `Read(//home/you/projects/agent-lab/**)`. The first version of the draft wrote `//{{LAB_DIR}}`, which fills to three slashes. The plan's criterion had said that, copying text from an older proposal, and the Evaluator sent the draft back. The code and its tests already expected two slashes. The second rule set covers the lab's transcript folder, where Claude Code keeps its session logs, named after the lab's path with `/` and `.` turned into `-`.

**These rules are the plan until the canary check runs.** Unverified, and listed in the backlog: Bash commands (`cat`, `grep`, `sed`, `git -C`, `python -c`), notebooks, whether a Read deny also covers Grep and Glob, symlinks and hard links, other clones of the lab, the `/app` mount, files in `~/.claude` outside the project folder, and whether the rule syntax works at all. Only a session in an exercise folder can show it, and only you can start one.

### Grading: a script produces output, someone judges it

`src/agent_lab/grade.py` grades a finished exercise folder. The idea, from first principles: a grader is a program that turns "did this work?" into something you can read. Here the program runs the answer key's **hidden tests** (tests the session never saw) against a copy of your finished folder, and prints every test's outcome, the failures with their errors, and the diff between the folder and its first commit. The Evaluator, or you, judges from that output. A script that issued a bare "pass" or "fail" would be one more thing to trust blindly.

Three decisions follow.

**Grade on a copy.** The folder and the key are copied to a temporary folder, the hidden tests sit outside the copied folder, and everything is removed afterwards. Running someone's code is running untrusted code (the session that wrote it could have put anything in it), so nothing the code does should land in your folder, in the key or in the lab. Tests check that the folder is byte-identical afterwards, `.git` included.

**Skipped is not passed.** A test passes only if the report says it passed and pytest exited 0:

```python
passing = sum(outcome == "PASSED" for _, outcome, _ in cases)
if not problem and not cases:
    problem = "no hidden tests ran"
elif not problem and code != 0 and passing == len(cases):
    problem = f"pytest exited {code}"  # every test passed, yet pytest reports a problem
passed = not problem and passing == len(cases)
```

(From `grade` in `src/agent_lab/grade.py`.) Why this matters: a `conftest.py` that skips everything makes pytest exit 0 with nothing failed. If "no failures" meant "passed", skipping the tests would be the cheapest way to pass. So skipped, xfailed, errored and missing results, a crash and a timeout all count as not passed, and "no hidden tests ran" is a failure too.

**Keep the folder from changing how tests are run and counted.** The grader controls those things when grading starts, so it uses its own pytest config (`-c`, `--rootdir`, `--confcutdir`), runs Python isolated (`-I`), puts the copied folder last on `sys.path`, and takes the diff before any graded code runs. The folder's own `conftest.py`, `pytest.ini` or plugins are never loaded. Output that the folder controls is printed indented with `  | `, so it can't pass for the grader's own lines; the last line is always the verdict, and the exit code is 0 for passed, 1 for not passed, 2 when grading couldn't start.

> [!watch-out]
> **The fake report is real, and the grade is not enough: read the diff.** The grader reads results from a JUnit XML report that pytest writes. Graded code runs in the same process tree, so it can find the report's path (it is on `sys.argv`), write a passing report and exit before pytest does. The Evaluator of Task 2 did exactly that, with a few lines ending in `os._exit(0)`, and the grade said "passed". The module's docstring says this plainly:
>
> ```
> The defense, under this threat model, is that the forging code is in the diff,
> which is taken before any graded code runs. So whoever reads a grade must read
> the diff, not only the verdict line.
> ```
>
> A script can't stop code from lying inside the process that it runs. The honest defense is that the lie leaves a trace, and a person (or an Evaluator told to) reads the trace. Also not defended: a session that rewrote its git history or nested a git repo in its folder hides that part of the diff, and code that exhausts memory or disk. Those need a sandbox or a lab-held copy of the starting state. The container is the boundary, and the module says it is not a sandbox.

> [!question]
> **Should the grader be protected, like the answer keys?** The hidden tests are protected (`evals/datasets/**`). But `grade.py` isn't, and an agent that could edit the runner could make it report a pass whatever the tests say. Today only the lab's Builder edits it, on a branch you review. The risk grows in Piece II, when dev agents are graded by the same runner. This is in `documentation/backlog.md`, waiting for you.

### How it was tested, and what the tests could not see

A test that passes proves little unless it can fail. Builders and Evaluators therefore use **mutation testing** by hand: change the code on purpose in a small way (a "mutant") and check that a test now fails. A mutant no test catches is a **survivor**, and points at a weak test.

In this session it decided two verdicts, both **revise**:

- **Task 1 (`exercise`).** The Evaluator found that the JSON escaping of the lab path was untested (the mutant survived), that the path wasn't normalized before going into the rules (so a trailing `/`, `..` or `* ( ) [ ] ?` made rules that match nothing), and that the README claimed `make exercise` worked before it was wired. The revision also fixed two things that could lose your work: a failed replace deleting the old folder, and `.gitignore` dropping tracked files. Re-check: 39 exercise tests, `make check` 150 passed, 8 of 8 Evaluator mutants killed.
- **Task 2 (`grade`).** The criteria were met, but 10 of the Evaluator's 15 mutants survived: the docstring claimed hardening (exit-code cross-check, git config programs, worktree pinning, empty key, symlinks, one root commit, system config, process-group kill) that no test checked. The revision tested those lines. Re-check, capped at 5 mutants: 42 grade tests, `make check` 192 passed, 5 of 5 killed.

The lesson is about docstrings: a comment that says "this is defended" is a claim, and the mutant is how you check it.

> [!note]
> A follow-up remains: the test for the process-group kill depends on timing (a 5 s timeout, a 1 s check) and could be flaky on a slow machine.

> [!question]
> **Does a mutation test belong in every test run?** Not here. The mutants are run by hand, by the Evaluator, as a check on the tests. Running them automatically needs a tool and takes time. What carries over is the habit: before you trust a test, break the code it guards and see whether it notices. It also has a price, covered next.

### Why this session ran long

The session started at 22:33 (+0400) and was about two hours in by the end of Task 2. You asked "why so long" and asked for the answer to be kept. The orchestrator's account, from git timestamps and agent durations (`reproduced-here`):

- Each task is four cold-started agent runs (Builder, Evaluator, Builder revision, Evaluator again), and each re-reads the decision, code and tests.
- Mutant sweeps are slow: one `-k grade` run takes about 37 seconds, because each test starts pytest and git. Task 2's Evaluator ran 15 mutants; its Builder ran 13 more.
- The orchestrator widened Task 2 beyond the Planner's criteria, adding defence against a cheating session. That turned it into a security task and drove the revision.
- The redirect (research, decision, re-plan) took about 35 minutes. It was worth it, but it isn't build time.

The proposal that follows is in `documentation/backlog.md`: "Sessions run long; keep tasks to the plan and cap mutation runs". It waits for you.

## Homework

**Run it** (no API calls, no cost). With Docker running, from the repository root:

```bash
make practice-test
make test ARGS='-k "exercise or grade"'
make exercise NAME=nope; echo "exit $?"
make grade NAME=nope; echo "exit $?"
ls -ld ~/agent-lab-practice
```

**Observed (`reproduced-here`, the Evaluator, 2026-12-21):** `make exercise NAME=nope` exit 2, "unknown exercise 'nope'. Exercises: none yet"; `make grade NAME=nope` exit 2, "a name looks like 01-vague-bug"; `make test ARGS='-k exercise'` 43 passed; `-k "exercise or grade"` 81 passed; `make check` 192 passed; the host folder was empty afterwards. Earlier (2026-12-20, the Evaluator): `-k grade` 42 passed.

**Expected (not observed):** `ls -ld` shows the folder owned by you, not root. A real `make exercise NAME=01-...` can't be tried: no exercise exists, and it would refuse anyway until the settings template is approved.

**Break it on purpose, the injection.** Run it in a scratch copy of the repo, not the real one:

```bash
make exercise NAME='x;touch INJECTED'; ls INJECTED
```

Expected: exit 2 for an unknown exercise and `ls` says no such file. (The Evaluator observed this for 16 payloads.) To see the hole, change `"$$LAB_NAME"` in the `exercise` recipe back to `$(NAME)` in the scratch copy: the Evaluator's mutant M1 did that and the marker appeared. If the marker doesn't appear, say so in an `/ask`.

**Run the tools directly, inside the container** (the earlier route, still valid):

```bash
make shell
# then:
uv run python -m agent_lab.exercise 01-nothing --into /tmp/exercises --lab-dir /home/<you>/projects/agent-lab
```

Expected: exit 1, naming the missing settings template. Observed by the orchestrator on 2026-12-21 with `/home/u/projects/agent-lab` as the lab path (`reproduced-here`).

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

**Break it on purpose.**
1. *Break the splitter.* In `practice/splitter/money.py`, change `by_remainder[:leftover]` to `by_remainder[:leftover - 1]` and run `make practice-test`. Expected: the tests that check a split adds up fail. **Observed (`reproduced-here`, the orchestrator, on a throwaway copy of `practice/`, 2026-12-20):** they failed, among them `test_weighted_split_adds_up_exactly`. The orchestrator saw only the tail of the output, so these are examples, not a full count. Undo with `git checkout practice/splitter/money.py`.
2. *Break the grader's rule that skipped is not passed.* In `src/agent_lab/grade.py`, change `passing = sum(outcome == "PASSED" ...)` so that `"SKIPPED"` also counts, and run `make test ARGS='-k grade'`. Expected: the test for criterion (e), a skipped or xfailed hidden test counting as not passed, fails. This is an expected result, not observed; undo with `git checkout src/agent_lab/grade.py`. To see the real thing, you can build the cheat yourself later: a `conftest.py` that skips every test makes pytest exit 0, and the grader must still say "not passed".

> [!watch-out]
> WSL sets a shell variable `NAME` to the machine's hostname. `make` reads environment variables as its own, so a plain `make exercise` would have tried to use an exercise named after the host. The `Makefile` therefore uses `$(origin NAME)` and takes `NAME` only when it was given on the command line. Quoting against a crafted value is now done; see "Wiring it to `make`".

## Check yourself

1. Why must the host create `~/agent-lab-practice` before Docker mounts it, and why do the deny rules take the lab's host path, not `/app`?
2. Name two invariants of the expense splitter, and say why they make a planted bug easier to set and to grade than a bug in a to-do list.
3. Why is an exercise folder outside the lab with its own one-commit git history a stronger guard than a deny rule on the answer-key folder? Name two leaks the deny rule can't close.
4. Hidden tests all "pass" because a `conftest.py` skips them. Why must the grader say "not passed", and what must you still read after a grader says "passed"?

## Evidence

- Expense splitter, commit `8b12577`: the Evaluator ran `make practice-test` (67 passed), `make check` (111 passed), confirmed the lab's run collects 0 practice tests, smoke-tested the CLI and its error paths, and ran a throwaway 20,000-case split and settle-up check with no violation (`reproduced-here`, orchestrator's report of the Evaluator's run; the Reporter did not re-run). Known gaps: `test_store.py`'s "nothing is saved" test never reaches the rollback, and the CLI's error messages for an empty group or duplicate `--among` names are confusing. The CLI has no `--weights` option, which makes it a natural feature exercise.
- Decision: `documentation/decisions/2026-12-20-exercises-run-outside-the-lab.md` (accepted 2026-12-20). The sources it cites are `vendor-claim`, `consensus` and `practitioner-report` as labelled above; none was re-read by the Reporter.
- `agent_lab.exercise`, commits `5568a12` and revision `88b823d`: first verdict revise, re-check `make test ARGS='-k exercise'` 39 passed, `make check` 150 passed, 8 of 8 Evaluator mutants killed, no protected file changed (`reproduced-here`, the Evaluator's run, from the backlog's task log). Follow-ups: a double failure in `_move_into_place` can still lose the old folder; `\` and `{}` aren't refused in the lab path; wording.
- `agent_lab.grade`, commits `896f33d` and revision `f701b0f`: first verdict revise (10 of 15 mutants survived), re-check `make test ARGS='-k grade'` 42 passed, `make check` 192 passed, 5 of 5 mutants killed, no protected file changed (`reproduced-here`, the Evaluator's run). The fake-report route was reproduced by the Evaluator (`reproduced-here`): graded code wrote a passing report and called `os._exit(0)`, and the grade said "passed".
- The earlier in-lab restore (`0cc4bfc`, 9 exercise tests, 6 of 7 mutants killed) is replaced by the code above. That evidence no longer describes the code.
- Wiring, commit `b7414c8` (accepted): the Evaluator re-ran the commands listed in "Wiring it to `make`", 5 of 5 `Makefile` mutants killed, `make check` 192 passed (`reproduced-here`). Open: no automated test of the guards; `_check_destination` compares container paths. A stray `exercise-injected` file from the Builder's first test is still in the lab root until you delete it.
- Settings template draft, commits `7cd13e9` and `077b50b` (accepted after one revision, `reproduced-here`): the Evaluator filled the draft on a scratch copy in the container and got valid JSON, six rules, `Read(//home/<you>/projects/agent-lab/**)`, the transcript key, no placeholder left and no `///`; `evals/` untouched. Open: the proposal's older text still says `//{{LAB_DIR}}/**`.
- Not observed: a folder made by `make exercise`, or a run of `make grade`, on a real exercise (none exists); the settings template as a file (not written, protected); a Claude Code session in an exercise folder trying to reach the lab. The claim that the deny rules keep it out is a plan, not a result. The `//` path syntax is from memory of the Claude Code docs (`vendor-claim`).
