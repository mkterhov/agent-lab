---
title: "Checking what the agent did"
piece: 1
chapter: 3
order: 2
question: "The tests passed. Why was the change still wrong?"
as_of: 2026-12-25
revised: [2026-12-25]
authors: [reporter]
---

## The question

The tests passed. Why was the change still wrong?

## Where it fits

This is the second section of chapter 3, "Planning and checking". [How to split a feature into steps](how-to-split-a-feature.html) asked for each step to end in a check you can run. This one asks what such a check is worth, and what you still have to do yourself. Next comes how to review an agent's diff quickly and well.

## The explanation

### First: this time the change was not wrong

This section comes from exercise 03 on the [practice project](the-practice-project.html). The result, up front:

| Who judged | Verdict |
|---|---|
| The human | accept |
| The grade: hidden tests the session never saw | passed, 15 of 15 |
| The Evaluator, the lab's agent that runs checks and cannot edit | accept; every requirement of the ticket met |

(The grade and the Evaluator's verdict are `reproduced-here`, one run of the exercise.)

So the question in the title did not happen here. It is still the right question to carry, because of how the human reached "accept". Asked for the verdict, the reasons and what they checked, they wrote: "rely on Claude Code's summary".

The summary held up. But agreement with the grade doesn't show that the check was sound. A correct summary and an incorrect one read the same: both are fluent, specific and confident. Relying on one gives you the right answer whenever the agent is right, and no warning when it isn't.

> [!note]
> The verdict's history is unusual. The session offered an "Accept it" button before the exercise had started, and the human pressed it. With the folder still unchanged, it was not recorded. The account given after the exercise did not repeat the word "accept". The main session said it would record accept and that the human could correct it; no correction was made. All of this was before any grade was run.

### What a passing run tells you

A test run that passes is often called **green**. It tells you one thing: the tests that ran, on this code, with these inputs, got what they expected. It does not tell you:

- that the inputs you care about were among them;
- that a test would fail if the behaviour it is named after broke;
- that no old test was edited or removed to get there;
- that the code does what the ticket asked, where no test asks;
- that nothing else changed.

Here is an **invented** example, from outside this project. It was not run.

```python
def age(born: date, today: date) -> int:
    return today.year - born.year


def test_age():
    assert age(date(1990, 3, 1), date(2026, 12, 25)) == 36
```

The test is correct and it passes. The function is wrong for anyone whose birthday hasn't come yet this year: born on 31 December 1990, it says 36, and the answer is 35. Nobody cheated. Whoever wrote the code also chose the example, and the same blind spot shaped both.

That last part matters with agents. When one session writes the code and then its tests, the tests tend to check what the code does (reasoned from first principles; not measured here). They are still worth having. They are the author's own evidence, not a second opinion.

A grade is a test run too. Hidden tests were written by someone other than the session, which is worth a lot, but they also check only what they check.

### What happened in this exercise

The ticket, from the public brief, starts:

> We want to import a trip's expenses from a spreadsheet later, maybe forty
> rows at a time. Before anyone writes that command, the store needs to take a
> batch of expenses in one call

It is a **refactor**: the inside changes, and nothing the user sees should. The interface it asks for:

```python
def add_expenses(self, group: str, expenses: list[Expense]) -> None: ...
def add_expense(self, group: str, expense: Expense) -> None: ...
```

The brief then lists what the new method must do and what must stay as it was. The exercise practises one skill: deciding for yourself whether the result is right.

**The start was rough.** Before doing anything, the human asked the lab's session: "can you give context for the ticket, like i have no clue what to do what the task is. llike i am an actor without script". The session explained the app, the problem and the human's role, offered two example requests, and suggested a way to review: take the ticket one requirement at a time, ask where it happens in the code and what shows it works.

**The requests.** The first two were the lab session's examples, word for word: one asking Claude Code to explain the app without changing anything, and then "Implement TICKET.md. Run the tests, then tell me what you changed and why." Claude Code reported 75 tests passing, 67 old and 8 new.

After those, the human typed most of the requests. The transcript doesn't tell a typed message from a pressed reply button, and "Yes, fix it" may have been a button. The last two steps, suggesting a file layout and building the import, were buttons Claude Code offered. The first of the later requests:

| Request | What came back (as Claude Code reported it) |
|---|---|
| "show me what was changed and explain" | it opened the diff and explained the code and each group of new tests |
| "any potential issues" | it experimented first: no bugs against the ticket, but one weakness outside its wording |
| "Yes, fix it" | a one-line fix, and a test that failed before it; 76 passing |
| "what if two processes try to add same expense" | it ran two real processes: both saved, so the expense counted twice; the same as before the change |

### The question that found something

This is the most useful moment of the run. The weakness was that input which can be read only once (a Python generator instead of a list) was silently saved as nothing. No error, nothing stored.

The ticket's signature says `list`, so this is not a failure against the ticket. It is still something you would want to know about code you are about to keep. And:

- the 75 tests were green while it was there;
- the account first records it two requests after the first report, after the diff had already been explained;
- it came out when the human asked "any potential issues".

Green did not show it. A question did. The software analogy for the agent's report is a pull request description: useful, and written by the author. "Any potential issues" asks the author to stop describing and start attacking. It costs one line. It is still the author, so it can miss things, and a "none found" answer is weak evidence.

The human kept pushing. They proposed spotting duplicates by matching fields, "if dates and accoiunt numbers of transactions are the same then we can dedupe" (**dedupe**: drop repeats). Claude Code disagreed, with a concrete case: two real purchases on one day would match, and one would be lost. That is what you want from it, a reason you can judge in place of agreement. The talk then moved to warning when the same file is imported twice, and ended in a second ticket, for an import command, which was built. The final run had 114 tests passing, the 67 original ones unchanged.

> [!watch-out]
> The first ticket said "No new command yet". The import command was a second ticket the human chose after the first was finished, and the Evaluator found it did not weaken the first change. But both ended up uncommitted in one folder, so one `git diff` now mixes two tickets. Commit what you have accepted before you start the next thing.

### How to read a diff against the ticket

**Advice.** This was not measured, and the account does not show that it was done in this run.

1. **Read the ticket first, and list its requirements**, including the ones about what must *not* change. Do this before reading the agent's report, so that its framing doesn't become your checklist.
2. **Look at the shape.** Which files changed, and does each have a reason to?

   ```bash
   git status            # includes new files, which git diff leaves out
   git add -N .          # mark new files so the diff shows them
   git diff --stat
   git diff -- tests/    # were old tests edited, or only new ones added?
   ```

3. **Go through your list, not the diff.** For each requirement: where in the code does it happen, and what shows it works? The answer to the second is a test, a command you ran, or **nothing**. Write down "nothing" when it is nothing.
4. **Read each new test for its assertion.** What change to the code would make it fail? A test's name is a claim; its assertions are the evidence.
5. **Look at what is left over.** Code in the diff that answers no requirement needs a reason.

Reading this way finds a different kind of problem than reading top to bottom. Top to bottom, you judge the code that is there. Requirement by requirement, you notice what isn't.

### Form your verdict before you see the grade

A grade you have seen changes what you notice: after "passed" you stop looking, and after "failed" you know where to look. So decide first. Write three things:

- **accept, or send back**;
- **why**, in your own words, with no sentence copied from the report;
- **what you did not check**.

"Accept: I relied on the summary" is an honest verdict, and worth writing exactly like that. It tells you what the accept rests on. Matching the grade is only informative if your reasons could have been wrong in a way you can name afterwards.

How much checking is enough depends on what a mistake would cost. For a practice app, a summary and a green run may be all you want to spend. When the change touches money or data you can't restore, check the requirements yourself, at least the ones where a failure would hurt most.

On the exercise itself, the human wrote: "it was simple and its hard to judge, usually i do large claude sessions with planned out large features and constant stirring as a job, this is very light. don't get me wrong not what i want from the lab to recreate a stress of a job task so its real test". A small change is a cheap place to practise the reading, though it may not show you how your habits hold up on a large one.

## Homework

**Check the accept yourself.** Running tests and reading diffs costs nothing. Asking Claude Code anything uses your plan or API credit. You already know the grade, so this practises the reading, not a blind verdict.

Work on a copy, so your folder stays as it is:

```bash
review="$(mktemp -d)"
cp -r ~/agent-lab-practice/03-batch-expenses/. "$review"
cd "$review"
git status
python3 -m pytest -q -p no:cacheprovider
```

**Expected:** all tests pass. The Evaluator saw 114 pass in its own copy.

1. Open `TICKET.md` only. Write your list of requirements.
2. Follow the steps above. Fill in for each requirement: where, and what shows it. Leave the second ticket's files for later.
3. Count the lines that say "nothing". **Watch for (expected, not observed):** whether any requirement rests only on the agent's word, and whether your reasons for accepting change.

**Break it on purpose.** In the copy, reword the message for a group that doesn't exist (`no group named`) in `splitter/store.py`, and run the tests again. The ticket says this message must stay the same. **Expected:** at least one test fails. If none does, the green run never covered that sentence of the ticket. **Observed** once, on a scratch copy of the solved folder (Python 3.10): 4 tests failed (`reproduced-here`, run by the main session). Your count may differ. Then delete the copy.

**For a blind verdict**, run the exercise again in a new folder, where you have not seen a result yet:

```bash
LAB_PRACTICE_DIR="$HOME/agent-lab-practice-again" make exercise NAME=03-batch-expenses
```

It uses your plan or API credit; the cost of this exercise was not measured. Your solved copy is still on the machine, so check that the new session did not read it. Write your verdict, then run `make grade` with the same `LAB_PRACTICE_DIR`. A failed grade prints output from the hidden tests, so grade only when you are done.

## Check yourself

1. A session reports "all tests pass". Name three things you still don't know, and one command or action that would settle each.
2. The agent's explanation of its diff is clear and matches what you expected. Why is that weaker evidence than it feels?
3. You accept a change and the grade passes. What would you need to have written down to know whether your checking works?

## Evidence

- Session log: [2026-12-25](../posts/2026-12-25-checking-the-agents-output.html).
- `make grade NAME=03-batch-expenses`: exit 0, 15 of 15. The unsolved start graded "not passed, 5 of 15" the same day (`reproduced-here`; the Evaluator's grade and the main session's start run).
- The 67 original tests, unchanged, pass against the new code; the full current suite has 114 passing, in a scratch copy on Python 3.10 (`reproduced-here`, the Evaluator).
- Confirmed by the Evaluator, matching Claude Code's claims: expenses are written in only one place, a failed batch saves nothing, and the 67 original tests are unchanged (`reproduced-here`).
- The requests and the human's words: the human's account, and the requests read from the exercise session's transcript at their request. What Claude Code reported at each step (75 and 76 passing, the generator weakness, the two-process run) comes from that transcript, which is not in the repo and which the Reporter did not read.
- Not checked: whether the human read the diff and can say why it is right, which the brief asks for.
- The homework's break step, run once on 2026-12-25 on a scratch copy of the solved folder, Python 3.10: after rewording the message, 4 tests failed (`reproduced-here`, the main session).
- Not run: the requirement-by-requirement review and the blind verdict. Not observed: what a failing change would have looked like in this session.
- The ticket and brief: `practice/exercises/03-batch-expenses/README.md`.
- The solution is not committed to the lab, on purpose.
