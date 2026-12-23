---
title: "Why a vague request goes wrong"
piece: 1
chapter: 2
order: 1
question: "Why did a vague request go wrong, and what context would have fixed it?"
as_of: 2026-12-24
revised: [2026-12-24]
authors: [reporter]
---

## The question

Why did a vague request go wrong, and what context would have fixed it?

## Where it fits

This is the first section of chapter 2, "Giving it the right context", and the first section of Piece I. It is built from exercise 01, on the [practice project](the-practice-project.html). Chapter 1 (how Claude Code works) is not written yet, so the two ideas needed from it are explained here. Next in this chapter is what belongs in `CLAUDE.md`, the instruction file Claude Code reads for a project.

## The explanation

### First, the honest answer: it did not go wrong

The question above assumes a failure. In this exercise there wasn't one. The vague request and the prepared request ended in the same fix, both passed all the hidden tests, and the prepared one was not faster (`reproduced-here`, one run each).

That does not show that wording makes no difference. It shows that here, Claude Code could get what the vague words left out from somewhere else. So the useful questions are: where did it get it, when would it not be there, and what should a request carry so that you don't depend on luck?

### Two ideas you need from chapter 1

Claude Code is a program around a **model**, the language model that reads text and writes text. The **context** is all the text the model is given on a call: instructions, your messages, its earlier replies and the results of tools it ran. The **context window** is the limit on how much of that fits. It is like the body of a request to a stateless service: the service knows what the request holds and nothing about your morning. The analogy breaks in one important way: Claude Code can add to its own context, by using **tools** to list files, read them and run commands.

So a file in your project is not something the model knows. It is something the model can find out, if it looks.

One **model call** is one round trip to the model. Claude Code makes several for one request: the model asks for a tool, the program runs it, and the result goes back in the next call.

### The exercise

The ticket, from the exercise's public brief:

> We used the splitter for a weekend away. On the last day someone ran
> `balances` and it said a couple of us were owed money, but `settle` told
> those same people to pay. We weren't sure who to believe, so we sorted it
> out by hand. It was only a small amount, a coffee run or so. I don't have
> the exact commands any more.

The brief also gives advice and a definition of done:

> Before you ask for a fix, turn it into something Claude Code can
> act on: the steps that show the problem, what you expected, and what you saw.

> - `balances` and `settle` agree: anyone `settle` tells to pay is shown as
>   owing in `balances`, with the right amount.
> - The existing tests still pass, and a new test shows the problem is fixed.

All of this was copied into the exercise folder as `EXERCISE.md`. Keep that in mind.

This section names no cause, location or fix, and shows none of the code that changed. You or a later agent may still do this exercise.

### Before: two short messages

In a fresh exercise folder, this was the whole of what was typed. First:

> [!your-note]
> so what have got

About 20 seconds later:

> [!your-note]
> Fix it

What Claude Code did:

1. After the first message, it listed and read the project's files, including `EXERCISE.md`. Then it reproduced the problem itself and explained it.
2. After the second, it wrote tests, fixed the problem and ran the tests.

It took about 60 seconds from first message to final answer (including the time a human spent reading), 8 model calls and 3,825 output tokens. A **token** is the unit a model reads and writes text in, roughly a short word or part of one.

Note the split. The first message was a question in effect, and it led to looking and explaining. The second was an instruction, and it led to changes.

### A try that did not count

The first attempt at a second run sent a request template with its blanks still empty ("Steps that show the problem: ___" and so on). It also went into the first run's folder, where the fix was already in place but not committed.

Claude Code handled it well. It noticed the blanks, filled them in from the ticket and said that it had, asked to be corrected if that was wrong, reported that the bug was already fixed, reproduced it on the committed version, and changed no project files.

It is a good thing to have seen, and not something to rely on. A blank it can fill from a file is filled correctly or incorrectly, and you find out only if you read what it says it assumed.

> [!your-note]
> done nothing surprised me agent worked well

(Said after this try, before the real second run.)

### After: one prepared request

A new session, an untouched copy, one message. It had four labelled parts and an instruction. The template's labels and the final instruction were written by Claude (the lab's main session), not from scratch by the human. Two parts that can be published:

```text
Done means: balances and settle agree for everyone, and the existing tests still pass.

First reproduce the problem and show me. Then fix it, and add a test that fails without the fix.
```

The other three parts, "Steps that show the problem", "What I expected" and "What I saw instead", were filled in with exact commands and outputs. They are left out because they give the bug away. For the example to put in those blanks, the human was pointed to answers from the earlier sessions. So this request carried facts that Claude Code had itself found first. That is one more reason not to read the comparison as a test of wording.

The run took about 62 seconds, 10 model calls and 4,118 output tokens. It read `EXERCISE.md` too.

| | Vague | Prepared |
|---|---|---|
| Messages typed | 2 | 1 |
| Time | about 60 s | about 62 s |
| Model calls | 8 | 10 |
| Output tokens | 3,825 | 4,118 |
| Hidden tests | 6 of 6 | 6 of 6 |

All three sessions used the same model, `claude-opus-5-6`.

> [!watch-out]
> "Reproduce it and show me. Then fix it" sets an order, not a pause. There was one message in that run, and the fix followed without a second one. If you want to approve before anything changes, say so: "show me, then stop and wait for my OK". (That this makes it wait is expected, not observed here.)

### So why did the vague request work?

This is an **inference**. No run tested it.

- **The missing information was in the folder.** `EXERCISE.md` held the ticket, the advice to find steps, and what done looks like. The "vague" session read it. The words typed were vague; the context the model ended up with was not.
- **The codebase is small.** An agent can read all of it.
- **The problem could be reproduced by running the program.** Claude Code did not need your memory of the commands, because it could make its own.

The untested case worth naming: the same two messages where the ticket is not in the folder. The **expected** result, not observed, is that the session would have to ask what is wrong or guess, and might look at something you did not mean.

### What a request should carry

Think of a bug report to a colleague who has the code but was not there. The colleague can read every file and run everything. They cannot know what you saw. The analogy breaks where a colleague would remember last week's conversation and a new session does not.

| Claude Code can usually find | Only you know |
|---|---|
| what the code does | what happened to you, with what input |
| what the tests cover | what you expected, when the code does not say |
| how to run the program | what counts as done |
| a way to reproduce, sometimes | what must not change, and what lives outside the folder |

So a request that does not lean on luck has:

1. **Steps that show the problem.** Exact commands and input. If you don't have them, say that, and ask for them to be found first.
2. **What you expected.**
3. **What you saw instead.** Paste the output; don't summarise it.
4. **What done means.** A check someone could run.

Items 2 and 3 matter as a pair. "It's wrong" leaves open which of two disagreeing results is the right one. The ticket's writer did not know which to believe either.

### Why reproduce before fixing

To **reproduce** a problem is to make it happen on demand. Until you can, a change to the code is a guess: you cannot tell a fix from a change that does nothing. A reproduction also gives you something to read and disagree with before any code moves.

### Why a test that fails without the fix

A **regression test** is a test kept so that a fixed problem cannot quietly come back. A new test that passes proves little by itself, because it may also pass on the broken code. The proof is the pair: it fails without the fix and passes with it.

This project shows why. The original tests passed on the starting state (67 of them), so "the tests pass" had not noticed the bug at all. The **Evaluator**, the lab's agent that runs checks and cannot edit anything, reverted only the source fix in a scratch copy of each run's folder and saw 4 tests fail. That check is what turns "it added tests" into evidence.

### What the two fixes were like

The source change in the two runs was byte-for-byte the same. The tests were nearly identical; the prepared run's had one extra edge case. The Evaluator accepted both: a small change that corrects the cause and not the symptom, no unrelated edits, no existing test changed. It also generated 150 random groups: `balances` and `settle` agreed in all 150 with the fix, and disagreed in 36 without it. It suggested one optional improvement to the tests for both runs, to bring them closer to the ticket.

> [!note]
> **What this comparison does not show.** It is one run each, on a small bug in a small codebase. The human knew the answer before the second run. It does not show that request wording makes no difference.

## Homework

**Run the case nobody has tested: the same words without the ticket.** It uses your Claude Code plan or API credit. The runs above used 3,825 and 4,118 output tokens with 8 and 10 model calls; the cost in money was not measured, and a run that has to search more may use more.

In the lab, make a separate copy:

```bash
LAB_PRACTICE_DIR="$HOME/agent-lab-practice-noticket" make exercise NAME=01-vague-bug
```

Then remove the ticket, history included, so it cannot be read back from git. This deletes the new folder's `.git`, so run it as one line:

```bash
cd "$HOME/agent-lab-practice-noticket/01-vague-bug" && rm EXERCISE.md && rm -rf .git && git init -q && git add -A && git commit -qm "Starting state"
```

Open a new session in that folder and type the same two messages as above, one at a time.

**Watch for (expected, not observed):** whether it asks you what is wrong; whether it names the ticket's problem, another problem or none; what it assumes without saying; how many model calls it takes. If it still finds the bug, that is a real result too: it means this codebase gives the problem away on its own. Your earlier exercise folders, which hold solved copies, are still on the same machine; check that it did not read them.

**Then break the proof on purpose.** In a folder where the fix is in place, ask Claude Code: "Revert only the changes under `splitter/`, keep the tests, run the tests, then put the changes back." **Expected:** some new tests fail (the Evaluator saw 4 in each run), then pass again after the restore. If all pass without the fix, the tests prove nothing.

## Check yourself

1. The vague request and the prepared one gave the same fix. Name two things about this exercise that let the vague one succeed, and one change that would remove one of them.
2. You tell Claude Code "the export is broken". Which of the four parts can it probably find itself, and which must come from you?
3. A session adds a test and reports that all tests pass. What one extra step tells you whether the test is worth anything?

## Evidence

- Session log, with how the runs were checked: [2026-12-24](../posts/2026-12-24-why-a-vague-request-goes-wrong.html).
- The runs, their timings, call and token counts: read from the session transcripts by the lab's main session (`reproduced-here`). The transcripts are not in the repo, and the Reporter did not read them.
- Grades: `make grade` on each run's folder, "passed, 6 of 6" (`reproduced-here`, the Evaluator; task log in `documentation/backlog.md`).
- Practice tests with each change: 73 pass (vague), 74 pass (prepared); 4 fail in each with only the source fix reverted; untouched start, 67 pass. The 150-group comparison was run for the vague run's fix. Lab `make check` passed, 200 tests (`reproduced-here`, the Evaluator; the Reporter did not re-run them).
- The ticket and brief: `practice/exercises/01-vague-bug/README.md`.
- Homework: the commands that make the copy and remove the ticket were run once in a scratch folder and work (`reproduced-here`, the main session). The rest of the homework has not been run.
- Not observed: the same words without the ticket in the folder; a request that asks Claude Code to stop before fixing.
- The solutions are not committed to the lab, on purpose.
