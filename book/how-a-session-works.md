---
title: "How a session works"
piece: 0
chapter: 0
order: 2
question: "How does a session in this lab work, and who does what?"
as_of: 2026-12-20
revised: [2026-12-20]
authors: [reporter]
---

## The question

How does a session in this lab work, and who does what?

## Where it fits

This is the second and last section of the front matter. [How do I read this book?](how-to-read-this-book.html) explained how to use the pages; this one explains the machinery that writes them, so you can judge how far to trust a page and so you can copy the design for your own dev agents. It builds on nothing else. Piece I (using Claude Code) comes next, and from there each section is either built by agents or made from an exercise you do. Piece II returns to this design when it asks what a dev agent should be allowed to do (chapter 10, "Making it safe").

The worked example throughout is the session that wrote this page, 2026-12-20, branch `day/2026-12-20`.

## The explanation

### One session, one section

You start a session with `/day`. It does one thing: it writes one book section. You can run several a day. Every session has the same skeleton, defined in `.claude/skills/day/SKILL.md`:

1. **Prepare.** A branch `day/YYYY-MM-DD` is cut from a clean `main`. Nothing is ever done on `main` directly.
2. **Plan.** The Planner picks the section and at most three tasks.
3. **Do the work.** What happens here depends on the session type (next part).
4. **Report.** The Reporter writes the section and a session log.
5. **Publish locally.** `make site`, then `make check`, then a commit on the branch.
6. **Ask you.** You see the section, the verdicts and the proposals, and you answer "Merge into main?". Nothing reaches `main` without your explicit yes, and nothing is pushed (pushing `main` publishes the site) unless you say so.

There are three kinds of session:

| Kind | Who does the work | Example |
|---|---|---|
| **Build** | agents build the tasks the section needs; the Planner, then a Builder and an Evaluator per task, then the Reporter | this session |
| **Exercise** (Piece I) | you do a planted exercise with Claude Code on the practice project; the Reporter turns the diff and your own account into the section | not run yet |
| **Update pass** | when every agent item in a stage's TODO is done, the Scout reads what changed on the stage's topics and the tasks update what the stage built | not run yet |

> [!note]
> "Fundamentals first" is the reason update passes exist. The lab builds a stage from its TODO without reading the news, then reads the news once, at the end of the stage, and acts on it only where it touches something already built. Between passes, news is ignored unless it breaks something.

### The five roles

Each role is a **subagent**: a separate Claude Code instance with its own instructions and its own list of allowed tools, defined in one Markdown file under `.claude/agents/`. The session itself, the main Claude Code conversation that you talk to, is the **orchestrator**. It runs each role in turn and passes only a distilled result from one to the next. It does this because subagents cannot start other subagents, and also because the lab studies exactly these boundaries.

| Role | Does | Tools in its front matter |
|---|---|---|
| Scout | reads the web at an update pass, writes the briefing | Read, Grep, Glob, Write, Edit, **WebSearch, WebFetch** |
| Planner | picks the section and at most 3 tasks, with acceptance criteria | Read, Grep, Glob, Write, Edit |
| Builder | implements one task: code, tests, exercises | Read, Grep, Glob, Edit, Write, **Bash** |
| Evaluator | runs checks, judges the diff against the criteria | Read, Grep, Glob, **Bash** |
| Reporter | writes the book section and the session log | Read, Grep, Glob, Write, Edit |

(Source: the `tools:` line in each of `.claude/agents/scout.md`, `planner.md`, `builder.md`, `evaluator.md` and `reporter.md`, read on 2026-12-20. `reproduced-here`. These files are not tracked in git, so there is no commit to link; see the proposal below.)

This session, in order: the Planner chose this section and three tasks; for each task a Builder wrote the code and an Evaluator ran the checks; the Reporter (this text) came last. There was no Scout, because this was not an update pass.

### Why the roles are separate

The design rule in `AGENTS.md` is: **the agent that reads the web never touches code, and the agent that touches code never reads the web.** The reason is **prompt injection** (text inside fetched content that tries to give the model orders). A web page is untrusted. If the same agent that read it could also edit code or run commands, a hostile page could try to make it do so. Splitting the two means the only thing that crosses from the web side to the code side is the Planner's distilled tasks, which are plain text a human can read.

The alternatives were: one agent that does everything (simplest, no boundary at all), or several agents sharing one context (no boundary either, since each would see the others' fetched text). The lab chose separate subagents with a thin hand-off, at the price of re-explaining the task at each step.

### Which parts are enforced, and which are promises

Here the written rule and the files on disk disagree, and the difference matters.

There are two ways to keep an agent from doing something. A **tool restriction** removes the tool, so the agent cannot do it however it is instructed. An **instruction** tells the agent not to; it holds only as long as the model follows it. Reading the five front-matter `tools:` lines:

- **Enforced by tools:** only the Scout has `WebSearch` and `WebFetch`. No other role can use the web tools. The Planner and the Reporter have no `Bash`, so they cannot run commands. The Scout has no `Bash` either.
- **Only a promise:** the Scout also has `Write` and `Edit`. `AGENTS.md` says the Scout "can't ... run shell commands, edit code", but its front matter lets it write any file, code included. Only its instructions ("You have no shell and must not touch code") stop it. The same holds for the Planner and the Reporter, who are meant not to edit code but have `Write` and `Edit`.
- **Only a promise, in the other direction:** the Builder has `Bash`. Its instructions say "You have no web access, by design", but a shell can reach the network (for instance with `curl`), so "never reads the web" rests on its instructions.
- **Only a promise:** the Evaluator "can't edit anything" is also a convention. It has no `Edit` or `Write`, but `Bash` can write files.

So the boundary is half enforced. The strongest piece is the one that matters most: web tools sit in exactly one role. But the other half, that the web reader cannot change code, is not enforced by tools.

The permissions file adds one more layer. These are the "ask" rules from `.claude/settings.local.json`, which make Claude Code stop and ask you before it edits a protected path or runs a risky git command:

```json
"ask": [
  "Bash(git merge:*)",
  "Bash(git push:*)",
  "Edit(./AGENTS.md)",
  "Write(./AGENTS.md)",
  "Edit(./.claude/**)",
  "Write(./.claude/**)",
  "Edit(./evals/datasets/**)",
  "Edit(./evals/graders/**)"
]
```

This protects the files you said agents must not change on their own. It does not stop a Scout from writing a Python file under `src/`.

> [!watch-out]
> Do not read `AGENTS.md`'s "Can't" column as a security guarantee. It is a statement of intent. Two proposals are waiting for you in `documentation/backlog.md`: one to enforce the boundary with tools (drop `Write` and `Edit` from the Scout, or add a hook that refuses its writes outside the briefing; and decide whether to keep the Builder away from the network), and one to put `.claude/agents/` and `.claude/skills/` under git. The second matters here too: those files are protected, but they are untracked, so a change to a role's tools leaves no history to review.

> [!inside-claude-code]
> Subagents are Claude Code's own feature, and `tools:` in a subagent's front matter is its real allow-list. That is why the Planner cannot run a shell here and why the web tools are confined to the Scout. Hooks, which run your own script before or after a tool call, are the usual way to add a rule the tool list cannot express, such as "the Scout may write only under `journal/`". The book returns to hooks in chapter 5. `as_of` 2026-12-20, so check the current Claude Code docs for the exact syntax before relying on this.

### The approval rules

Agents may commit on `day/*` branches, one commit per task, with the task and its evidence in the message. They may not merge into `main`, push, force anything, rewrite history or delete a branch without your approval. Merges use `git merge --no-ff`, so every session stays visible as one merge commit.

Some files need your approval to change at all (the **protected files**): `AGENTS.md`, `.claude/agents/**`, `.claude/skills/**`, `.claude/settings*.json`, the eval datasets and graders and the practice project's answer key, the `authors` keys in `site.yaml`, and anything you wrote (posts with a human author, `> [!your-note]` callouts, your questions). An agent that wants one of these changed writes a **proposal** in `documentation/backlog.md` and in its session log. The reasoning is in `AGENTS.md`: a system that can rewrite its own rules, its own grader or its own answer key will eventually optimise those instead of the work.

### The worked example: what this session built

The Planner's job for this section was to ask: what does the page need that does not exist yet? It found three gaps in the site builder, and the Builders closed them, one task each.

**Task 1 (commit `0fcd349`): tie sections to the outline.** The previous section had a watch-out saying nothing checks that the numbers in a section's front matter agree with `book/outline.md`. Now the build fails if they disagree. This is why this page's `question` has to equal the outline entry character for character:

```python
for section in sections:
    if section.question not in first_index:
        raise SiteError(
            f"{file(section)}: question {section.question!r} matches no entry in {path}"
        )
for earlier, later in itertools.pairwise(sections):
    if first_index[earlier.question] > first_index[later.question]:
        raise SiteError(
            f"{file(earlier)} {earlier.position} comes before {file(later)} "
            f"{later.position} in reading order, but {path} lists {later.question!r} "
            f"before {earlier.question!r}; fix the front matter or the outline"
        )
```

(From `check_sections_follow_outline` in `src/agent_lab/site.py`.) It compares only neighbouring pairs. That is enough because the sections are already sorted, and "comes no later than" is transitive: if every neighbour is in order, the whole list is. Comparing relative order rather than chapter numbers means the outline's chapter numbering can change without breaking the build.

> [!note]
> The Evaluator accepted the task and noted two gaps that the acceptance criteria did not ask about: an outline that lists the same question twice, and two sections that share one question, are not detected. Both are small and nothing in the repo triggers them today.

**Task 2 (commit `b9272bf`): render the glossary.** `book/glossary.md` is not a section, so it had no page. A short loader reads it as a note through the same escaping Markdown path as everything else:

```python
def load_glossary(path: Path) -> Note | None:
    """The book's glossary, or None when there is none (then no page links to it).

    It is a plain note, not a section: it has no place in the reading order, and it goes
    through the same escaping Markdown as every other page.
    """
    return load_note(path) if path.is_file() else None
```

It becomes `site/book/glossary.html`, and the book index and every section page link to it when it exists. Reusing the existing note template and the existing safe path, instead of writing a second renderer, means the glossary cannot be a new way to inject HTML. A test (`test_glossary_escapes_script_and_strips_javascript_links`) checks it.

**Task 3 (commit `9d6cece`): the home page leads with the book.** The home page used to list journal posts. It now shows the site title, a link to `book/`, and the written sections in outline order. The posts moved to `log.html`, and the nav has Book and Log on every page. The feed is unchanged.

Each task was accepted at its first evaluation. After each acceptance a separate commit updated the backlog's task log, which is why the branch has seven commits for three tasks.

> [!question]
> **Why do the Builders need tests that already exist to change?** Each Builder had to adapt existing tests and fixtures to the new behaviour, and said so. For example, Task 1 made a section with no `outline.md` a build failure, which older test fixtures did not provide. That is a change of behaviour, not a bug, and the Builder's report named it. An Evaluator should check that such a test change follows from the task and does not just weaken a test until it passes.

## Homework

**Run it** (no API calls, no cost). With Docker running:

```bash
make test ARGS='-k "outline or glossary or home or log_page"'
make site
make serve
```

Open `http://localhost:8000/` and `http://localhost:8000/book/`.

**Expected (not observed by the Reporter; the Reporter has no shell):** the home page links to `book/` and the two written sections and shows no post titles; "Log" in the nav lists the session posts; the book index links to a Glossary page. For the counts the Evaluators observed, see the Evidence part.

**Read the boundary yourself.** Run `head -5 .claude/agents/*.md`. Expected: five `tools:` lines that match the table above. Then ask: for each "Can't" in the table in `AGENTS.md`, is there a matching tool missing from that role's line?

**Break it on purpose.** Change this section's `question:` by one word and run `make site`. Expected: the build stops with a message naming `book/how-a-session-works.md` and the question, saying it matches no entry in `book/outline.md`. Before this session, the same change silently left the entry unlinked on the book index. Undo the change afterwards.

## Check yourself

1. Name one thing the five roles are prevented from doing by their tool lists, and one thing they are only told not to do.
2. A change to `.claude/agents/scout.md` is wanted. Who can make it, and what does an agent do instead?
3. Why does the build now fail when a section's question is reworded, and what does a failing build tell you that a silently unlinked index entry did not?

## Evidence

- Tool lists and the instruction texts quoted above: read from `.claude/agents/*.md` and `.claude/settings.local.json` on disk on 2026-12-20 (`reproduced-here`). These files are not tracked in git, so there is no commit to cite and no history to check; whether they changed earlier is not known.
- Task 1, commit `0fcd349`: the Evaluator ran `make test ARGS='-k outline'` (12 passed) and `make check` (91 passed) (`reproduced-here`, orchestrator's report of the Evaluator's run; the Reporter did not re-run). Known gaps: duplicate outline questions and two sections sharing a question.
- Task 2, commit `b9272bf`: `make test ARGS='-k glossary'` 8 passed, `make check` 98 passed, and a real-repo build produced `book/glossary.html` (`reproduced-here`, same caveat).
- Task 3, commit `9d6cece`: `make test ARGS='-k "home or log_page"'` 10 passed, `make check` 108 passed, feed diff empty (`reproduced-here`, same caveat).
- After this section was added, the orchestrator ran `make site` (3 posts, `site/book/` with `glossary.html`, `how-a-session-works.html`, `how-to-read-this-book.html`, `index.html`) and `make check` (exit 0, 108 passed) on branch `day/2026-12-20` (`reproduced-here`).
- Not yet observed: a browser view of the home page or the glossary.
- The explanation of why separating roles reduces prompt-injection risk is design reasoning from `AGENTS.md`, not something measured here. Nothing in the lab has tested whether a Scout can be made to write code by injected text.
