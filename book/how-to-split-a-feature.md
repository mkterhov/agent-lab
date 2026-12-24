---
title: "How to split a feature into steps"
piece: 1
chapter: 3
order: 1
question: "How do I split a feature into steps an agent can finish?"
as_of: 2026-12-24
revised: [2026-12-24]
authors: [reporter]
---

## The question

How do I split a feature into steps an agent can finish?

## Where it fits

This is the first section of chapter 3, "Planning and checking". It builds on [Why a vague request goes wrong](why-a-vague-request-goes-wrong.html), which covers context, tools, model calls, tokens and what "done" should mean. That section was about one bug. This one is about a feature, which touches several places and leaves more room to choose. Next comes why a change can pass its tests and still be wrong.

## The explanation

### First, what happened here: nothing was split

This section comes from exercise 02 on the [practice project](the-practice-project.html). The exercise is meant to practise planning and splitting. The planning happened. The splitting did not: the plan was approved whole, unchanged, and built in one batch. The result was accepted and passed all 17 hidden tests (`reproduced-here`, one run).

So this run shows **no benefit from splitting**, and could not have: no step-by-step run was made to compare with. What follows keeps two things apart:

- **Observed:** what Claude Code did in this run.
- **Advice:** how to split. It is reasoned from first principles, not measured here, and no outside source is cited for it. Treat it as something to try.

### The exercise

The ticket, from the public brief:

> `settle` tells us who should pay whom, but once someone has actually paid,
> the splitter has no way to know. Every time we run `settle` it asks for the
> same money again. We want to record a payment when it happens, see the
> payments we have recorded, and have `balances` and `settle` take them into
> account.

The brief then lists two new commands, `payment add` and `payment list`, their exact output, the cases that must fail, and what done looks like.

The folder Claude Code worked in was prepared differently from the one `make exercise` creates. It held the ticket as `TICKET.md`, with no advice about planning and no mention of an exercise or a grade. That was the human's concern before starting: "would it be better if we don't use words like exercise for the agent". Whether it changes what the agent does has not been measured.

### Plan first

The request, typed in **plan mode**, was:

> "i want to make this feature, can you investigate and figure out how to do it @TICKET.md"

`@TICKET.md` puts that file into the request. Plan mode is a setting in which Claude Code investigates and proposes, and waits for your approval before it edits your project. The software analogy is a design review before the pull request. It breaks in that nothing forces the build to follow the design afterwards.

In this run Claude Code read every file, tried to run the existing tests (the test runner, pytest, was not installed), and presented a plan about 36 seconds after the request.

**Why read a plan before code exists.** A wrong decision costs one sentence to correct in a plan. Once it is in code, it costs a diff to read, a change to request and another diff to check, and later work may already rest on it. The plan is also where you see what Claude Code has decided for you wherever the ticket was silent.

This run has a real example. The ticket says `payment add` must exit 1 with a message starting with `error: ` when the amount is not valid. The plan said that two unusual amounts would not do that, and that it would leave them alone because `expense add`, which already exists, behaves the same way:

| Amount | What happens | What the ticket's rule asks |
|---|---|---|
| `-abc` | taken as an option: usage message, exit 2 | `error: ...`, exit 1 |
| a 20-digit number | crashes with an `OverflowError` traceback | `error: ...`, exit 1 |

Neither records a payment. Leaving them is a reasonable choice. It is still **your** choice: read strictly, the ticket's rule is not fully met, and the tests Claude wrote do not cover either input. The plan said so openly, before any code existed, which was the moment to answer "fix these too" or "fine, leave them".

It also named a choice the ticket leaves open. Look for that kind of line. A plan's list of things to know about, or things out of scope, is often worth more of your attention than its list of files.

The plan was not changed. The human's account: "the plan looked fine to me detailed enough as this is an exercise it looked good enough to me as it was."

### The shape of the plan

The plan had a short context, an approach **grouped by file** (three source files and the README), a list of behaviour to know about, the tests to add and three ways to verify. It was clear: "the plan was good i liked the card it was clear to me".

It had no stopping points. Nothing in it said "after this, run something, show me, and wait". A list of files tells you *where* changes go. It does not tell you *when* you can check them.

### What happened after approval

1. Claude Code put pytest in a temporary folder and ran the existing tests **before changing anything**: 67 passed. That was in the plan.
2. It sent 20 edits and a check command in one batch. The model had written all of them before the first result came back.
3. The edits waited. More than four minutes passed before the first result, then the rest arrived a few seconds apart. That fits approving them one by one; the approval screen itself was not observed.
4. One check run after all the edits: 90 tests passed, the ticket's example matched, and each listed error case was run.
5. A final report, which repeated the behaviour to know about. Nothing was committed.

So the tests ran **before the first edit and after the last, never in between**. It worked. Had the last run failed, the cause could have been in any of the 20 edits.

The human's account of the approvals: "the requests for approval was maybe too tedious".

Approving edit by edit looks like review, but you see one fragment at a time, before anything has run. **Advice:** move your attention from each edit to each step. Let the edits of one small step through, then read that step's diff and run its check.

> [!note]
> Claude Code can be set to accept file edits without asking, and the approval of a plan is one place to choose that. This was not tried or checked here. Whatever you choose, keep the stop at the end of a step.

### What makes a step finishable

**Advice.** A step is finishable when it has:

1. **One outcome.** You can say it in a sentence about behaviour: "a recorded payment shows up in the list". "Edit the second file" is a task with no outcome.
2. **A check that can be run.** A command and the output you expect, or a test. Without one, "done" means the agent says so.
3. **A change small enough to review.** You can read its whole diff in one sitting. No number of lines has been measured for this.

The closest analogy is a series of small commits that each leave the build green. It breaks in that an agent will not stop between them unless you ask it to.

### How to choose the order

**Advice.** Split by behaviour you can observe, not by file. Ask of each step: when it is finished, what can I run? A step that changes something no command reaches yet leaves you only the agent's own tests to go on.

Then order the steps so that:

- each uses only what earlier ones built;
- the first is a thin path all the way through, so a wrong assumption shows early;
- tests arrive with the step they test, not in a batch at the end.

Here is the public ticket split that way, using only the behaviour the brief states. **This is an illustration. It was not run.**

| Step | Outcome | Check |
|---|---|---|
| 0 | You know the starting state | the existing tests pass; write down the count |
| 1 | A payment can be recorded and seen | `payment add` prints nothing and exits 0; `payment list` prints `cy paid ann 4.83` |
| 2 | Bad input is refused | each error case exits 1, stderr starts with `error: `, and `payment list` is unchanged |
| 3 | Recorded payments count | the brief's example: after the payment, `settle` prints only `bob pays ann 1.83` |

Why this order: you cannot see from the command line that `balances` counts a payment until a payment can be recorded. Step 2 comes before step 3 so that bad records are refused before anything relies on them. Swapping steps 2 and 3 would also be defensible.

A request that asks for this (expected to work, not tried here):

```text
Split this into steps. Each step adds one behaviour I can check by running a command.
For each, give the command and the expected output. Then do step 1 only, run the
tests, show me the result and stop.
```

### When reality departs from the plan

A plan is a guess made before the work. In this run the code matched it: every planned part and test is there, with only two small additions (`reproduced-here`, the Evaluator, the lab's agent that runs checks and cannot edit).

The one departure was in the setup. The plan said to install pytest in a virtual environment, a separate folder for a project's Python packages. That failed because a system package was missing. Claude Code said so in one line, installed pytest into its temporary folder another way, and went on. That was fine here, because the goal and your project were untouched. A departure that changes what gets built deserves a stop.

**Advice** for a departure like that:

1. **Stop at the step where it shows.** Do not let the agent work around it and carry on.
2. **Ask which assumption was wrong**, in one or two sentences.
3. **Re-plan what is left**, and read the new plan as carefully as the first.
4. **Go back if you need to.** Commit after each step you accept, so there is a known good state to return to.

### When not splitting is fine

This run is a fair example. The feature was small, the ticket gave exact output, the codebase is small, and tests already existed. One batch passed. The human's choice to let it finish was reasonable. Asked afterwards what they would do differently, they answered: "i am not sure it was fine I think, worked as i would expect".

**Advice:** split when you could not review the whole diff in one go, when the ticket leaves real decisions open, when a late failure would be expensive to trace, or when an early step tests an assumption the rest depends on. If none of these holds, a plan you have read plus one check at the end may be enough.

## Homework

**Do what this run did not: build it step by step.** It uses your Claude Code plan or API credit. The one-batch run took 10 model calls and 13,708 output tokens, plus 63,993 input tokens written to the cache and 657,306 read back from it (stored input that is cheaper to resend). The cost in money was not measured. Stopping after each step is **expected** to use more.

In the lab, make a separate copy:

```bash
LAB_PRACTICE_DIR="$HOME/agent-lab-practice-steps" make exercise NAME=02-record-payments
```

This folder contains `EXERCISE.md`, which advises planning and splitting, so your run starts from different context than the one above. If you have done the exercise before, your solved copy is still on the machine; check that the session did not read it.

1. Start a Claude Code session in `$HOME/agent-lab-practice-steps/02-record-payments` and switch it to plan mode.
2. Ask for a plan, then send the splitting request above.
3. **Read the plan.** Does every step have a command and an expected output? What does it say it will not do?
4. At each stop, run the check yourself in the exercise folder before you say "go on". For step 1:

```bash
db="$(mktemp -d)/trip.db"
python3 -m splitter --db "$db" group create trip
python3 -m splitter --db "$db" member add trip ann
python3 -m splitter --db "$db" member add trip cy
python3 -m splitter --db "$db" payment add trip cy ann 4.83
python3 -m splitter --db "$db" payment list trip
```

**Expected** last line: `cy paid ann 4.83`. Read the step's diff with `git diff`, then commit.

**Watch for (expected, not observed):** whether it really stops; whether a later step changes what an earlier one built; whether you find something to correct at a stop that you would have missed in one large diff. If you find nothing, that is a result too.

Then try the two unusual amounts from the table with `payment add`, followed by `echo $?`. The behaviour in the table is what one run's solution did; yours may differ.

**Break it on purpose.** After the last step, ask: "Change the word `paid` in the output of `payment list` to something else, run the tests, then put it back." **Expected:** at least one test fails. If none does, the check for step 1 lived only in your terminal.

**Grade last.** When you are completely done:

```bash
LAB_PRACTICE_DIR="$HOME/agent-lab-practice-steps" make grade NAME=02-record-payments
```

A failed grade prints output from the hidden tests, which gives away what they check. After reading it, your further changes are no longer a blind attempt.

## Check yourself

1. "Update the second source file" is offered as step 2 of a plan. What two things is it missing, and how would you rewrite it?
2. A plan says an input the ticket calls an error "stays out of scope". What are your options, and when is it cheapest to choose?
3. The tests pass before the first edit and fail after the twentieth. What would a split have changed about finding the cause?

## Evidence

- Session log: [2026-12-24](../posts/2026-12-24-how-to-split-a-feature.html).
- The run, its order of events, timings and token counts: read from the session transcript by the lab's main session (`reproduced-here`, one run, `claude-opus-5-6`). The transcript is not in the repo, and the Reporter did not read it.
- The verdict: `make grade` passed, 17 of 17; the folder's tests went from 67 to 90; the new tests failed for each of six deliberate breakages of the code; the two unusual amounts behave as in the table, and `expense add` on the starting code does the same (`reproduced-here`, the Evaluator's own runs).
- The ticket and brief: `practice/exercises/02-record-payments/README.md`.
- Not observed: a step-by-step run; whether splitting would have changed anything.
- Run once by the main session, in scratch copies: the homework's `make exercise` and `make grade` commands (the start grades "not passed, 0 of 17"), and the step 1 commands against this run's finished code.
- Not run: the splitting request, the illustrated steps, and the rest of the homework.
- The solution is not committed to the lab, on purpose.
