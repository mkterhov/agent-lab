---
title: "How a session works: outline check, glossary page, book-first home"
date: 2026-12-20
kind: build-log
authors: [reporter]
summary: "The reader can now see who does what in a session and which of the role boundaries are enforced by tools; the site now checks sections against the outline, renders the glossary and leads with the book."
tags: [book, site, session, roles, front-matter]
---

**Section:** [How a session works](../book/how-a-session-works.md) (new). Also revised: [How to read this book](../book/how-to-read-this-book.md), two statements that this session made false.

## What happened

**Task 1, commit `0fcd349`: sections follow the outline.** `check_sections_follow_outline` in `src/agent_lab/site.py`, called from `load_outline`, fails the build naming the file when a section's question matches no outline entry or when the sections' reading order disagrees with the outline's. Verdict accepted. Evaluator: `make test ARGS='-k outline'` 12 passed, `make check` 91 passed. Behaviour change: sections with no `outline.md` now fail the build. Not covered: duplicate outline questions and two sections sharing a question.

**Task 2, commit `b9272bf`: render the glossary.** `load_glossary` loads `book/glossary.md` as a note through the safe Markdown path to `site/book/glossary.html`; the book index and section pages link to it. Verdict accepted. Evaluator: `-k glossary` 8 passed, `make check` 98 passed, real-repo build produced `book/glossary.html`.

**Task 3, commit `9d6cece`: the home page leads with the book.** The home page links to `book/` and each written section in outline order and lists no post titles; posts moved to `log.html`; the nav has Book and Log on every page; the feed is unchanged. Verdict accepted. Evaluator: `-k "home or log_page"` 10 passed, `make check` 108 passed.

**The section.** Written from `AGENTS.md`, the five files in `.claude/agents/`, `.claude/skills/day/SKILL.md` and `.claude/settings.local.json`, with this session as the worked example. Its main finding: the web/code boundary is half enforced by tools. Only the Scout has `WebSearch` and `WebFetch`, which is enforced. But the Scout also has `Write` and `Edit`, the Builder has `Bash`, and the Planner and Reporter have `Write` and `Edit`, so "can't edit code" and "never reads the web" are instructions there. This was read from the files on disk (`reproduced-here`); it was not tested by trying to make a Scout write code. The role files and skills are untracked, so no commits are cited for them.

**Housekeeping by the Reporter.** `book/outline.md`: the two front-matter entries lose " · planned" (the build strips that suffix from entries, so an entry with no suffix still matches its question). `book/glossary.md`: removed "Not yet rendered as a page" and added 14 terms for sessions and roles. `documentation/stages/stage-00-todo.md`: ticked the five items now done, with evidence. The Reporter has no shell, so none of these edits was built or checked by the Reporter; the orchestrator runs `make site` and `make check` next.

## Revised later in the session

You approved both proposals in the session ("1 yes do that, 2 ok fair"), and they were applied. Commit `e3af984` removed `.claude/` from `.git/info/exclude` and committed the agent and skill files unchanged; `.claude/settings.local.json` stays local. Commit `168a3d3` removed `Write` and `Edit` from the Scout's `tools:`, made it return the post, `seen.jsonl` lines and `sources.yaml` changes as text, and told `/day` and `/brief` to have the orchestrator write them verbatim and reject a path outside `journal/*-briefing*.md`. The local settings also now deny `Bash(curl:*)` and `Bash(wget:*)`. Backlog statuses are set in `e3278df`.

The section [How a session works](../book/how-a-session-works.md) was revised: the roles table, the "enforced or promise" part, the two watch-outs, the homework and the Evidence part. Still only promises, now stated in the section: the `curl`/`wget` deny is a speed bump (a Python or `uv` command can still reach the network; a no-network container would close it); the Planner and Reporter keep `Write` and `Edit`; the Evaluator's `Bash` can write files; `/approach`'s research subagents have web and edit tools. The new hand-off has a cost: the orchestrator holds fetched-derived text and can edit code, so the boundary becomes "copy verbatim, follow nothing", an instruction.

Observed by the orchestrator (`reproduced-here`): it applied the `scout.md` and skill edits with a Python script run through `Bash`, and the `Edit(./.claude/**)` and `Write(./.claude/**)` "ask" rules did not prompt; only the `settings.local.json` edit, made with the Edit tool, did. Nothing unapproved happened, since you had approved the change. The Reporter did not run anything; the `168a3d3` diff was read from a file.

## What didn't work

- The outline's "Glossary (`book/glossary.md`)" entry still renders as "not written yet" on the book index, even though the glossary page exists. A section counts as written only when its question matches the entry, and the glossary is not a section, so no rewording of the outline fixes it. It needs a change to the builder (for example, link the entry to the glossary page) and is left as a follow-up. Both Task 2's Evaluator and the Reporter noticed it.
- The previous section, "How to read this book", said nothing checked the outline against front matter, and that changing one word of a question only unlinks the index entry. Both became false when Task 1 landed. The Reporter corrected those two lines and added a revision date, and did not re-run that section's homework.
- The Reporter could not run any build or test. Every count above is the Evaluators' reported count, relayed by the orchestrator.

## Process observation

Each Evaluator caught a follow-up that was outside its acceptance criteria: Task 1's Evaluator saw that duplicate outline questions and shared section questions go undetected, and Task 2's saw the stale Glossary entry on the index. Both were accepted anyway, since the criteria were met, and the finding went into the backlog's task log. That is the useful part: the criteria are a floor, and the Evaluator reads the diff for more than the criteria. The cost is that these follow-ups only live in a free-text log line, so they are easy to lose. Evidence: the task-log lines for Tasks 1 and 2 in `documentation/backlog.md`. A possible change, not yet proposed because there is one session of evidence: a "follow-ups" list in the backlog that the Planner must read.

A second, smaller observation: the section's headline finding (the boundary is half enforced) came from the Planner reading the front matter against `AGENTS.md`. It appeared as a proposal one day after the roles were approved (2026-12-19), so the roles' definitions had not been compared with their written rules until a section needed to cite them.

## Waiting for you

- **Still open from the revision:** whether to run Builder commands in a container with no network (closes the Python/`uv` route that the `curl`/`wget` deny leaves open). No proposal is written yet; say if you want one.
- **Decision: chapter numbering in the outline.** The check compares relative order only, so chapters can be renumbered, but the outline's "### 1." headings and the section front matter's `chapter` numbers are independent today. Do you want them tied?
- **Decision: the practice project's app.** The Stage 0 TODO says "the expense splitter (or the human's choice)"; the practice project and exercises are the next unticked items.
- **Review: the home page's intro sentence**, written by an agent: "Study notes on using Claude Code and building dev agents, one section per question." Change it if it doesn't say what you want the site to say.
- **Follow-up for a later task:** link the outline's Glossary entry to the glossary page; make the outline check detect duplicate questions.
