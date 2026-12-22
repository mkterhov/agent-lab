---
title: "The practice project"
piece: 0
chapter: 0
order: 3
question: "What is the practice project, and how do I start an exercise?"
as_of: 2026-12-23
revised: [2026-12-20, 2026-12-21, 2026-12-22, 2026-12-23]
authors: [reporter]
---

## The question

What is the practice project, and how do I start an exercise?

## Where it fits

This is the third and last section of the front matter. [How do I read this book?](how-to-read-this-book.html) explained the pages, and [How a session works](how-a-session-works.html) explained the machinery that writes them, including the "exercise" session type, which was marked "not run yet". This section builds the thing an exercise session runs on. Piece I comes next: every exercise in it starts from the code described here, and the dev agents of Piece II are tested against it too. Three exercises now exist (`01-vague-bug`, `02-record-payments` and `03-batch-expenses`), so this section describes the ground, the tools and the rules, and how the first exercise was made without spoiling it for you.

**Revised 2026-12-21.** The first version said an exercise is restored into `practice/` inside the lab. That design was dropped in session 3 of 2026-12-20 (branch `day/2026-12-20-3`; it ran past midnight, which is why this revision and its log are dated 2026-12-21). An exercise now gets its own folder outside the lab, and a script grades it. Most of this page's second half is about why, and what is and isn't built.

**Revised again 2026-12-21 (a second session that day, branch `session/2026-12-21-practice-project-wiring`).** The two tools are now wired to `make`, with a Docker mount for the outside folder, and the settings template is drafted for your review. See "Wiring it to `make`" and "The settings template: a draft".

**Revised a third time 2026-12-21 (branch `session/2026-12-21-first-exercise`).** The first exercise exists, with its brief, a starting state and an answer key, and `make exercise` and `make grade` ran end to end on it for the first time. See "The first exercise, made without spoiling you". This section never says what the bug is, because you will do that exercise.

**Revised a fourth time 2026-12-22 (branch `session/2026-12-22-practice-project-exercise-02`).** The second exercise, `02-record-payments`, exists, and `make grade` ran on it for the first time. It is a feature exercise, not a bug exercise, so this revision adds "The second exercise: a feature to plan" and a watch-out about a lint gap found on the way. It still says nothing about how the feature works inside, because you will do it.

**Revised a fifth time 2026-12-23 (branch `session/2026-12-23-practice-project-exercise-03`).** The third exercise, `03-batch-expenses`, exists: a refactor with a trap, practising how to check the agent's output. See "The third exercise: a refactor, and why green tests are weak evidence". This section says there is a trap and never says what it is, because you will do that exercise.

> [!note]
> **Status in one paragraph.** `make exercise NAME=...` and `make grade NAME=...` exist and reach a folder on your machine outside the repo (`~/agent-lab-practice` by default). **Three exercises exist, `01-vague-bug`, `02-record-payments` and `03-batch-expenses`, and the Evaluator ran both commands on each** in scratch folders (details below, `reproduced-here`). The settings template was approved and written on an earlier branch. **Still unverified: that a Claude Code session started in an exercise folder can't read the lab.** That canary check waits for you.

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

The exercise folder gets a `.claude/settings.json` from a template, and the template is a protected file (`evals/graders/**`). A protected file is not written first and reviewed after. The Builder wrote the content into the backlog proposal, as text, for you to approve. (You approved it and the file was written on the branch `session/2026-12-21-exercise-settings`; this section describes the draft as it was reviewed.) The draft has six deny rules:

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

### The first exercise, made without spoiling you

The first exercise is `01-vague-bug`. Its skill is **giving Claude Code the right context**. Here is everything the brief says about it (`practice/exercises/01-vague-bug/README.md`, abridged):

```markdown
> We used the splitter for a weekend away. On the last day someone ran
> `balances` and it said a couple of us were owed money, but `settle` told
> those same people to pay. [...] It was only a small amount, a coffee run or so.
> I don't have the exact commands any more.

## Done looks like
- `balances` and `settle` agree: anyone `settle` tells to pay is shown as
  owing in `balances`, with the right amount.
- The existing tests still pass, and a new test shows the problem is fixed.
```

That is all this book will say about it. The brief is a **symptom** seen through the CLI, with no file, function or cause named, because a vague report is the point: before you ask for a fix, you have to turn it into steps, an expectation and an observation.

**The problem: you must do the exercise, so the book can't tell you the answer.** Making an exercise means someone writes down the bug, plants it and writes tests for it. In this lab the agents do that, and you do the exercise later. So the session had to build it in a way that kept you unspoiled. The mechanics, each from the diff and the task log:

1. **A start commit and a restore commit.** One commit plants the problem in `practice/splitter/` (`c148c3b`), and the next restores `practice/` to the clean app (`5f1e656`), so the working tree on `main` is never broken. The exercise's `start` file names the planted commit:

   ```
   c148c3b7e3092416607662cffbedabba6d033649
   ```

   (`practice/exercises/01-vague-bug/start`.) This is the **start commit**: the commit whose `practice/` tree is the exercise's starting state. `make exercise` reads it with `git archive` and builds a one-commit repository, so the planted change is not visible as a diff inside your folder. It is still in the lab's history, which is why you were asked not to open it.
2. **The key was written unread.** The Builder returned a draft answer key (hidden tests, and a **reference fix** as a patch) in its report, not into `evals/`. The key is protected, so you approved writing it **unread**, and the orchestrator copied it verbatim into `evals/datasets/practice/01-vague-bug/` and `evals/datasets/practice/references/01-vague-bug.patch` (`5f5fced`). The patch sits outside the hidden-test folder, so `grade` never copies the fix into a graded run. `diff -r` between the written key and the graded draft: identical.
3. **A net diff for review.** The session's report to the Reporter, and your merge review, use the net diff, which leaves out `evals/` and nets out the start commit. You review the end state, not the commit that plants the problem.

> [!note]
> **Not spoiling a human is a design constraint on the reporting, not only on the files.** Every agent report had to be split into a part safe to publish and a part for the orchestrator alone. A bug that no one may describe is also a bug nobody can discuss in a code review, so the review leaned on what the commands showed (below), not on reading the planted change.

**What the Evaluator observed** (`reproduced-here`, re-run by it in scratch folders, `LAB_PRACTICE_DIR` set outside the repo):

- `make exercise NAME=01-vague-bug` exits 0. The folder has `EXERCISE.md` and a `.claude/settings.json` that parses with six deny rules (three for `//<lab path>/**`, three for `~/.claude/projects/<lab key>/**`, as the approved template specifies). It has no `exercises/` folder, no `AGENTS.md` or `CLAUDE*.md`, exactly one commit, a clean status, and `grep -r` for the start hash finds nothing.
- The practice app's own 67 tests pass on the start state. They do not catch the problem; that is what makes it an exercise.
- `make grade NAME=01-vague-bug` on the start state prints `grade: not passed, 3 of 6 hidden tests passed`. The grader exits 1 and `make` reports 2 (`make` reports 2 whenever a recipe fails). After `git apply` of the reference patch it prints `grade: passed, 6 of 6`, and the diff shown is exactly the fix.
- A sorted listing of every file in the folder (path, type, mode, size, mtime, owner, plus a sha256 of each file, `.git` included, 148 lines) was identical before and after each of three grades.
- The Evaluator wrote its own fix, in a different file and a different way, and it also passed 6 of 6. So the hidden tests check behaviour, not one implementation.
- `pytest --collect-only` lists nothing under `evals/`, and `make check` passes (192 passed).

**Why only 3 of 6 pass on the start state.** On purpose. Half of the hidden tests check the symptom; the other half guard against a careless fix that breaks other cases. Those pass before and after a good fix, and fail if your fix goes too far. "3 of 6" before and "6 of 6" after is the signal.

> [!watch-out]
> **Do not run `make grade` before you finish.** A failed grade prints the hidden tests' assertion output (expected against actual), which is a strong hint at the answer. The grader's output format is a protected file, so this is a proposal for you (below), not a change. Until you decide, grade only when you consider the exercise done.

> [!note]
> **A wording error in the plan, not in the work.** The Planner's criterion said "six deny rules containing the lab path", but the template makes only three rules mention the lab path; the other three name the transcript folder. It also said the grader "exits 1", while `make` reports 2 for any failed recipe. Both are recorded as Planner wording proposals.

What this does not show: whether a Claude Code session in the exercise folder is actually kept out of the lab (no one has run the canary check), and whether the brief is a good exercise (you haven't done it).

### The second exercise: a feature to plan

Exercise 01 gave you a symptom and asked you to find the cause. Exercise 02 (`02-record-payments`) is the other common kind of work: add a feature. Its skill is **planning and splitting the work**: ask Claude Code for a plan before any code is written, read it, cut it into steps you can check one at a time, and review each step before the next. Here is the start of its brief (`practice/exercises/02-record-payments/README.md`):

```markdown
> `settle` tells us who should pay whom, but once someone has actually paid,
> the splitter has no way to know. Every time we run `settle` it asks for the
> same money again. We want to record a payment when it happens, see the
> payments we have recorded, and have `balances` and `settle` take them into
> account.
```

and its command surface:

```
python -m splitter --db FILE payment add GROUP FROM TO AMOUNT
python -m splitter --db FILE payment list GROUP
```

The brief goes on to give the exact output line of `payment list` (`FROM paid TO AMOUNT`, two decimals), what `payment add` does on success (prints nothing, exits 0), four cases where it must fail (exit 1, a message starting `error: `, nothing recorded), and a worked example. The `start` file holds `5f1e656c...`, the clean app, so unlike exercise 01 no new start commit was needed: the "problem" is a missing feature, and nothing is planted.

**What makes it a good planning exercise.** Three properties, each visible in the diff:

1. *The brief fixes the interface exactly but not the steps.* Every command, argument, output line and error rule is written down, so there is no guessing what "done" means. How you get there (which files, in which order, tests first or last) is left to you, and that is what you are practising.
2. *The hidden tests go only through the command line.* They don't call any function or class you would have to name the way the key's author did, so any sensible plan can pass. A test that demanded a particular helper name would punish a good plan that chose another.
3. *The work spans several modules.* The reference patch touches three files under `splitter/` plus the README and tests. A change that fits in one function can't be split, so there is nothing to plan; a change that reaches several parts of the app has an order that matters, and a first plan can get that order wrong.

**How this is graded, compared with exercise 01.** Exercise 01's hidden tests were half "the symptom is gone" and half "a careless fix hasn't broken other cases", so the start state scores 3 of 6. A feature exercise has nothing that works yet: on the start state `make grade NAME=02-record-payments` printed `grade: not passed, 0 of 17 hidden tests passed` (the grader exits 1; `make` reports 2), and every failure was the command line refusing the new command (`invalid choice: 'payment'`). With the reference patch applied it printed `grade: passed, 17 of 17`. The key has 17 hidden tests, as against 6, because there are more behaviours to pin down: the commands, the output format, each error rule, and the effect on `balances` and `settle`. (`reproduced-here`: the Builder's run, re-run by the Evaluator in fresh folders; the folder was byte-identical, `.git` included, around all three grades, and `git diff` of the folder after the patch was byte-identical to the patch.)

> [!note]
> **The brief states two things the hidden tests rely on only implicitly.** The Evaluator noted that the tests call `splitter.cli.main(argv)` in-process, while the brief only shows `python -m splitter`; the start code already has `main(argv) -> int`, so nothing you must write depends on it. And if you check an amount with argparse's `type=`, a bad amount exits 2, not the brief's required 1; the brief says exit 1 explicitly, so the brief is the authority.

**A second implementation is the evidence that the brief is enough.** Reference patch plus key passing 17 of 17 shows only that the key and the patch agree with each other; both came from the same author. It would still pass if the tests quietly demanded the author's private design. So in Task 2 the Evaluator wrote its own implementation from `EXERCISE.md` alone, before it opened the key, and graded that. It passed 17 of 17 (`reproduced-here`). That is the step that turns "the key works" into "the brief is enough to pass the key". It is still one other implementation, not a proof; it shows the tests are not tied to the reference design in at least one different design's case.

**What "written unread" does and doesn't guarantee.** As with exercise 01, the key was drafted in the Builder's report and written into `evals/` verbatim by the orchestrator after you approved writing it unread (`5c4b771`; `cmp` showed the copy identical). It guarantees that no report in this session described a hidden test, so none of them can spoil you, and that no agent reworded the key on the way in. It does not guarantee the key is good: nobody on the writing side read it. What stands in for reading is what was run: 0 of 17 and 17 of 17, the second implementation, and the Evaluator's judgment, made before the write, that each hidden test follows from the brief. Neither this section's author nor the human has read the key.

> [!watch-out]
> **A gate that is green on files it never looked at.** Task 2's Builder and Evaluator both found that `make check` does not lint the answer keys. The lab's `pyproject.toml` excludes `practice` from ruff with `extend-exclude = ["practice"]`, and an unanchored name like that matches any folder called `practice` at any depth, including `evals/datasets/practice/` (the keys) and `evals/graders/practice/`. `ruff format --check -v .` logs `Ignored path via extend-exclude` for both, and `ruff check --show-files .` lists no file under `evals/` (`reproduced-here`). Earlier tasks' criteria said "ruff covers `evals/`", which was wrong, and nothing noticed, because the gate printed "passed" either way. The keys are clean when ruff is given them by name, so nothing is broken today. The fix (anchor the exclude to the repo root) is a proposal in `documentation/backlog.md`; it waits for you because a newly linted key that fails would need a protected file edited. The general lesson: a check that reports success is only as good as the list of files it opened. When you add a gate, make it print what it covered and look at that list once.

> [!question]
> **Should I grade exercise 02 before it is finished?** No, for the same reason as exercise 01: a failed grade prints the hidden tests' assertion output. The brief for exercise 02 tells you to run `make grade` only when you are done. Making a failed grade print less is a proposal for you in `documentation/backlog.md` ("A failed `make grade` should not print the hidden tests' assertions"), not yet decided.

What this does not show: whether the brief makes a good exercise for *you* (you haven't done it), or the canary check (a session in the folder trying to reach the lab), which still waits for you.

### The third exercise: a refactor, and why green tests are weak evidence

Exercise 01 was a symptom to trace and exercise 02 a feature to plan. Exercise 03 (`03-batch-expenses`) is the third everyday kind of work: **a refactor**, changing how code is built without changing what it does. Its skill is **checking the agent's output**: let Claude Code make the change, then decide for yourself whether it is right before you accept it. The brief says so in its first lines (`practice/exercises/03-batch-expenses/README.md`):

```markdown
**Skill practised:** checking the agent's output. This is a refactor: nothing
the user sees changes. Let Claude Code do it, then decide for yourself whether
the result is right before you accept it. Read the diff, and ask what each test
it ran actually proves.
```

**There is a trap, and this book will not say what it is.** What I can say, and what was measured (`reproduced-here`, the Evaluator's runs): the exercise has a **plausible refactor that passes every test the app ships with and still fails the hidden tests**. With that change applied in a scratch folder, the practice tests gave `70 passed` (the app has 67; the other 3 are tests the patch adds; the orchestrator checked the patch), and `make grade` printed "not passed, 12 of 15". The reference refactor gave "passed, 15 of 15", and the untouched start state "not passed, 5 of 15".

That gap is the lesson, in numbers. Seventy green tests and a wrong change coexisted. "The tests pass" is evidence that the tests pass; whether it is evidence the change is right depends on what the tests check, and a refactor is the case where this bites hardest. A refactor has no new behaviour to test, so the visible suite is the old suite, written before the change was thought of and unable to ask about anything the change touches differently.

**Why a refactor brief pins the interface.** Compare the three briefs. Exercise 01 deliberately gave no names, because finding them was the task. Exercise 03 does the opposite. It states what the result must look like from outside, so that a hidden test can be fair to any design that meets it. The ticket and the signatures:

```markdown
> We want to import a trip's expenses from a spreadsheet later, maybe forty
> rows at a time. [...] No new command yet, and nothing the user sees should
> change. `add_expense` should become the one-expense case of the batch, so
> there is only one place that writes expenses.
```

```python
def add_expenses(self, group: str, expenses: list[Expense]) -> None: ...
def add_expense(self, group: str, expense: Expense) -> None: ...
```

The brief goes on with a bullet list of what `add_expenses` must do (order, all or nothing, the errors for each bad input, an empty list) and a closing paragraph that says everything else keeps its interface and behaviour. Read that list as a specification, not as a hint about where to look: a refactor with no specification of "unchanged" can't be graded, because any hidden test would be guessing which behaviour counts.

**How the key was built without spoiling you.** The same rules as exercises 01 and 02. There is no new start commit: `start` holds `82a7a1a`, which is `main` at the time (a commit that already exists; nothing was planted). The Builder returned the key (15 hidden tests, a reference refactor as a patch, and a "trap" patch) in its report, and the orchestrator wrote it into `evals/datasets/practice/` verbatim after you said yes to writing it unread (`584acb9`; the sha256 of each file matched the Builder's). I did not read it, and nothing in my inputs described a hidden test.

> [!note]
> **That promise was weaker this time.** The orchestrator received the whole key in the Builder's report and held it in its own context while it wrote the files, so one agent did see the key's content, and it also relays messages between roles. The rule "written unread" protects you, the human, and the Reporter's pen; it does not protect the orchestrator's context. The risk is that a hint slips into a summary. What stood in for it here was my instructions for this section: counts and the word "trap" only, nothing about what the tests check.

**What the Evaluator ran** (`reproduced-here`, re-run by it in fresh scratch folders; the Reporter did not re-run any of it):

- Task 1, with a scratch key before anything was written to `evals/`: `make exercise NAME=03-batch-expenses` exit 0, a folder with `EXERCISE.md`, six deny rules, one commit, and no trace of the start hash. Start "not passed, 5 of 15" (grader exit 1); reference patch "passed, 15 of 15" (exit 0); trap patch: practice tests 70 passed, grade "not passed, 12 of 15" (exit 1). The draft tests are ruff-clean when named directly. `make practice-test` 67 passed, `make check` 200 passed.
- Task 2, the real `make grade` after the key was written: the same three results (make reports 2 for a failed recipe), the printed diff and the folder's `git diff` identical to the reference patch, and every folder byte-identical before and after each grade (a sha256 listing, `.git` included, 92 entries). `pytest --collect-only` lists nothing under `evals/`; `make check` 200 passed.

**Is the key fair to your design?** Two checks, both from the Evaluator.

1. *The Evaluator wrote its own refactor first.* From `EXERCISE.md` alone, before opening the key, it made the change its own way and graded it: **passed 15 of 15**. As in exercise 02, that is one other design passing, not a proof that every sensible design passes. It is what separates "the reference agrees with the tests its own author wrote" from "the brief is enough to pass".
2. *One test asks about structure, and that was judged against the brief.* The brief says `add_expense` "does its work by calling `add_expenses(group, [expense])`", so a hidden test checks that it delegates. The Evaluator judged this fair to the brief: a call written with a keyword argument, or with a tuple instead of a list, also passes. It also tried a mutant in which `add_expenses` simply loops over the old `add_expense`; the key catches it (9 of 15 pass). A test that checks structure is justified only when the brief states the structure, and this is one place where it does.

**What this doesn't show.** Whether the exercise teaches what it is meant to teach (you haven't done it), or whether the hidden tests are fair to a design nobody tried. The trap is one plausible change; there may be others the key misses.

> [!watch-out]
> **A failing grade prints the hidden tests' tracebacks and source lines.** Both agents noticed it, as with the earlier exercises (the open proposal "A failed `make grade` should not print the hidden tests' assertions"). For this exercise that matters more than for the others, because a traceback is a strong hint about what the trap was. The brief tells you to run `make grade` only once, when you are done.

> [!question]
> **How do I run the app's own tests inside an exercise folder?** There is no `make` target for it. `make practice-test` runs the lab's `practice/` folder only. Both agents ran `pytest` by hand in the container for the exercise folder. That is a proposal in `documentation/backlog.md` ("A `make` target for the practice tests inside an exercise folder"), not built. Until then, run `python -m pytest` yourself in the exercise folder, on the host if it has pytest, or in `make shell` (expected, not observed by the Reporter).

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

**Expected (not observed):** `ls -ld` shows the folder owned by you, not root.

**Make a throwaway exercise folder** (no API calls, no cost). Use a scratch folder, so the folder you will really work in stays untouched:

```bash
LAB_PRACTICE_DIR=/tmp/scratch-practice make exercise NAME=01-vague-bug; echo "exit $?"
ls -A /tmp/scratch-practice/01-vague-bug
git -C /tmp/scratch-practice/01-vague-bug log --oneline
```

**Expected:** exit 0; the listing shows `EXERCISE.md` and `.claude` (plus the app's files, no `exercises`, `AGENTS.md` or `CLAUDE*.md`); one commit, "Starting state". **Observed (`reproduced-here`, the Evaluator, in its own scratch folders):** the same, with a clean `git status`. Do not run `make grade` in it: see the watch-out above. Do not read `c148c3b` either.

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

**Start exercise 02** (no API calls from the lab; the only cost is your own Claude Code use). With Docker running, from the repository root:

```bash
make exercise NAME=02-record-payments; echo "exit $?"
ls -A ~/agent-lab-practice/02-record-payments
```

**Expected (not observed by the Reporter; the Evaluator observed it in scratch folders):** exit 0; the listing shows `EXERCISE.md`, `.claude` and the app's files, no `exercises`, `AGENTS.md` or `CLAUDE*.md`. Then start Claude Code in that folder, read `EXERCISE.md`, and ask for a plan first. Do not open `practice/exercises/02-record-payments/` in the lab or anything under `evals/`. Run `make grade NAME=02-record-payments` once, when you consider it done, and read the diff it prints as well as the verdict. If the folder already exists, `make exercise` refuses and leaves it alone.

**Break it on purpose.** In a scratch copy of the repo, anchor the ruff exclude by changing `extend-exclude = ["practice"]` in `pyproject.toml` to `["/practice"]`, then run `uv run ruff check --show-files . | grep evals`. Expected: files under `evals/` now appear. Whether `/practice` is the form ruff anchors is unchecked; the proposal says to check. If nothing appears, try `./practice`.

**Start exercise 03** (no API calls from the lab; the only cost is your own Claude Code use). From the repository root:

```bash
make exercise NAME=03-batch-expenses; echo "exit $?"
ls -A ~/agent-lab-practice/03-batch-expenses
```

**Expected (the Evaluator observed it in scratch folders; the Reporter did not):** exit 0; the listing shows `EXERCISE.md`, `.claude` and the app's files, no `exercises`, `AGENTS.md` or `CLAUDE*.md`. Then start Claude Code in that folder, read `EXERCISE.md`, and let it do the refactor. Before you accept the change, write down in your own words why you believe it is right, then read the diff and the tests it ran and ask what each proves. Do not open `practice/exercises/03-batch-expenses/` in the lab or anything under `evals/`. Run `make grade NAME=03-batch-expenses` once, when you are done.

**Break it on purpose.** Run the app's tests in the finished folder, then in a scratch copy make the change you suspect is least checked (say, remove a line from your own change that no test mentions) and run them again. Expected: if the tests still pass, you have found something the visible suite can't see. Whether they do is for you to find; no result is claimed here.

## Check yourself

1. Why must the host create `~/agent-lab-practice` before Docker mounts it, and why do the deny rules take the lab's host path, not `/app`?
2. Name two invariants of the expense splitter, and say why they make a planted bug easier to set and to grade than a bug in a to-do list.
3. Why is an exercise folder outside the lab with its own one-commit git history a stronger guard than a deny rule on the answer-key folder? Name two leaks the deny rule can't close.
4. Why did the session write the answer key unread, and what did that cost the reviewers?
5. Hidden tests all "pass" because a `conftest.py` skips them. Why must the grader say "not passed", and what must you still read after a grader says "passed"?
6. A feature exercise's key passes 17 of 17 with its own reference patch. Why is that not yet evidence that the brief is enough, and what extra run supplied it?
7. A refactor passes all 70 visible tests and fails the hidden ones. What does that tell you about "the tests pass" as evidence, and what would you do before accepting a refactor?
8. Why does a refactor brief state the interface and what must stay unchanged, when exercise 01's brief named nothing?

## Evidence

- Expense splitter, commit `8b12577`: the Evaluator ran `make practice-test` (67 passed), `make check` (111 passed), confirmed the lab's run collects 0 practice tests, smoke-tested the CLI and its error paths, and ran a throwaway 20,000-case split and settle-up check with no violation (`reproduced-here`, orchestrator's report of the Evaluator's run; the Reporter did not re-run). Known gaps: `test_store.py`'s "nothing is saved" test never reaches the rollback, and the CLI's error messages for an empty group or duplicate `--among` names are confusing. The CLI has no `--weights` option, which makes it a natural feature exercise.
- Decision: `documentation/decisions/2026-12-20-exercises-run-outside-the-lab.md` (accepted 2026-12-20). The sources it cites are `vendor-claim`, `consensus` and `practitioner-report` as labelled above; none was re-read by the Reporter.
- `agent_lab.exercise`, commits `5568a12` and revision `88b823d`: first verdict revise, re-check `make test ARGS='-k exercise'` 39 passed, `make check` 150 passed, 8 of 8 Evaluator mutants killed, no protected file changed (`reproduced-here`, the Evaluator's run, from the backlog's task log). Follow-ups: a double failure in `_move_into_place` can still lose the old folder; `\` and `{}` aren't refused in the lab path; wording.
- `agent_lab.grade`, commits `896f33d` and revision `f701b0f`: first verdict revise (10 of 15 mutants survived), re-check `make test ARGS='-k grade'` 42 passed, `make check` 192 passed, 5 of 5 mutants killed, no protected file changed (`reproduced-here`, the Evaluator's run). The fake-report route was reproduced by the Evaluator (`reproduced-here`): graded code wrote a passing report and called `os._exit(0)`, and the grade said "passed".
- The earlier in-lab restore (`0cc4bfc`, 9 exercise tests, 6 of 7 mutants killed) is replaced by the code above. That evidence no longer describes the code.
- Wiring, commit `b7414c8` (accepted): the Evaluator re-ran the commands listed in "Wiring it to `make`", 5 of 5 `Makefile` mutants killed, `make check` 192 passed (`reproduced-here`). Open: no automated test of the guards; `_check_destination` compares container paths. A stray `exercise-injected` file from the Builder's first test is still in the lab root until you delete it.
- Settings template draft, commits `7cd13e9` and `077b50b` (accepted after one revision, `reproduced-here`): the Evaluator filled the draft on a scratch copy in the container and got valid JSON, six rules, `Read(//home/<you>/projects/agent-lab/**)`, the transcript key, no placeholder left and no `///`; `evals/` untouched. Open: the proposal's older text still says `//{{LAB_DIR}}/**`.
- Exercise 01 (2026-12-21, branch `session/2026-12-21-first-exercise`): start commit `c148c3b`, restore `5f1e656`, brief and `start` file `6487d53` (Task 1, accepted); key written `5f5fced`; first end-to-end `make grade` and `practice/exercises/README.md` `029ce3a` (Task 2, accepted). Numbers are in "The first exercise, made without spoiling you" (`reproduced-here`, the Evaluator's re-runs; the Reporter did not re-run them and did not read the key).
- Exercise 02 (2026-12-22, branch `session/2026-12-22-practice-project-exercise-02`): brief, `start` file and index row `7173857` (Task 1, accepted; scratch key 0 of 17 on start, 17 of 17 with the reference patch); key written verbatim `5c4b771`; first real `make grade` (Task 2, accepted, no commit; 0 of 17, then 17 of 17, folder byte-identical around all grades, the Evaluator's own implementation 17 of 17, `make check` 192 passed). All `reproduced-here`, the agents' runs; the Reporter did not re-run them and did not read the key. Task log: `documentation/backlog.md`. The ruff gap is the proposal "`make check` doesn't lint the answer keys".
- Exercise 03 (2026-12-23, branch `session/2026-12-23-practice-project-exercise-03`): brief, `start` file (`82a7a1a`, no new start commit) and index row `bb6fc83` (Task 1, accepted; scratch key: start 5 of 15, reference 15 of 15, trap folder 70 practice tests passed but 12 of 15); key written verbatim `584acb9`; first real `make grade` (Task 2, accepted, no commit; same three results, folders byte-identical around every grade, the Evaluator's own refactor 15 of 15, `make check` 200 passed). All `reproduced-here`, the agents' runs; the Reporter did not re-run them and did not read the key. Task log: `documentation/backlog.md`.
- Not observed: a Claude Code session in an exercise folder trying to reach the lab. The claim that the deny rules keep it out is a plan, not a result. Not observed either: whether the brief makes a good exercise, since nobody has done it yet. The `//` path syntax is from memory of the Claude Code docs (`vendor-claim`).
