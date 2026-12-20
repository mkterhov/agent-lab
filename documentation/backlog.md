# Backlog

The Planner maintains this file. The human can add, reorder or veto anything here.

## Proposals awaiting the human

<!-- Changes to protected files, roadmap changes, new sources, new dependencies. Format:
### YYYY-MM-DD: <title>
- **Proposed by:** <role>
- **What:** ...
- **Why and evidence:** ...
- **Status:** open | approved | rejected (YYYY-MM-DD)
-->

### 2026-12-19: Fundamentals first; news is read only at a stage's update pass
- **Proposed by:** the human, in session (drafted by the orchestrator)
- **What:** Build each roadmap stage from its TODO without reading the news. When a stage's agent TODO items are done, the next `/day` is its update pass: the Scout reads what changed on the stage's topics since it started (including items parked for it), and the tasks update what the stage built. Mid-stage, news is acted on only when it breaks or deprecates something already built. Changes: `.claude/skills/day/SKILL.md`, `.claude/skills/brief/SKILL.md`, `.claude/agents/scout.md`, `.claude/agents/planner.md`, `.claude/agents/reporter.md`, `AGENTS.md`, plus README and roadmap.
- **Why and evidence:** The lab exists for the human to learn the fundamentals in order. On 2026-12-19 the first briefing produced three proposals about Stage 1 and Stage 3 topics while Stage 0 had barely started, which pulled attention ahead of the roadmap. The human's decisions in session: the Scout runs only at update passes; only breaking changes interrupt a stage.
- **Status:** approved by the human in session (2026-12-19); edits on `day/2026-12-19-restructure`, merge pending their approval.

### 2026-12-19: Show the human what changed, and keep the study context in the build log
- **Proposed by:** the human, in session (drafted by the orchestrator)
- **What:** The Reporter gets the day's full diff (it has no shell, so the orchestrator saves it to a file) and writes every excerpt from it. Its "What got built" section becomes a per-task walkthrough (what it does and why, the key code, how it fits, how to try it, what the evidence doesn't show), and "What to learn from today" becomes "Study", with depth matched to the concept. Before the merge question, the orchestrator shows the walkthrough. When the human asks to go deeper, the Reporter adds the answer to the build log, so the post stays the record. Changes: `.claude/skills/day/SKILL.md` (steps 5 and 7), `.claude/agents/reporter.md`.
- **Why and evidence:** After the 2026-12-19 day-2 run the human said they "didn't see what the changes were": step 7 showed only task names, verdicts and `git diff --stat`, and the Reporter wrote the build log from the agents' reports without seeing the code.
- **Status:** approved by the human in session (2026-12-19); applied on disk the same day. `.claude/` is untracked (`.git/info/exclude`), so the edits are on no branch; only this record is committed, on `day/2026-12-19-study`.

### 2026-12-19: A big-picture map, and a "big picture" section in every build log
- **Proposed by:** the human, in session (drafted by the orchestrator)
- **What:** New concept note `documentation/concepts/radar-pipeline.md`: the radar's pipeline for one article, which pieces exist and what each is for, and the road ahead by stage, written for a beginner. The Reporter opens every build log with "The big picture" (what the lab builds, the diagram with today's pieces marked, each piece in everyday terms, what it can't do yet), keeps the technical terms but pairs each with a plain explanation (so posts work as study material and reference), keeps the map and its glossary current. `/day` step 7 shows that section first. Changes: `.claude/agents/reporter.md`, `.claude/skills/day/SKILL.md`.
- **Why and evidence:** After the 2026-12-19 day-2 run and its Study rewrite, the human said they still didn't see "what this is about in the large scheme of things and how it fits", and asked for each day's post and summary to say what was added, why, and what the concepts are. They then asked to keep the jargon, blended with plain explanations, "so it can be used as study and referenced".
- **Status:** approved by the human in session (2026-12-19); the `.claude/` edits are applied on disk (untracked), the concept note and this record are on `day/2026-12-19-bigpicture`. Superseded 2026-12-19 by "The lab becomes a study book": the radar and its pipeline map are retired, and the big picture moves into the book.

### 2026-12-19: The lab becomes a study book about AI-assisted software engineering (direction and cleanup)
- **Proposed by:** the human, in their note [What I want from the lab](../journal/2026-12-19-what-i-want-from-the-lab.md) (drafted by the orchestrator)
- **What:** New goal: use Claude Code expertly and build dev agents; product agents later. A practice project with planted exercises replaces the radar. A book of study notes, organized as pieces, chapters and sections, replaces the daily build log, which shrinks to a changelog. Full design in `documentation/decisions/2026-12-19-the-lab-becomes-a-study-book.md`. The cleanup removes the radar code and tests, the radar-era posts and the radar concept note.
- **Why and evidence:** In session the human chose "a and c, small later b" (expert Claude Code use and their own dev agents now, product agents later), asked for a practice project rather than their real ones, and said the radar history isn't needed.
- **Status:** direction and cleanup approved by the human in session (2026-12-19); cleanup done on `day/2026-12-19-book`, merge pending their approval. The protected-file changes are the entries below.

### 2026-12-19: `AGENTS.md` for the new goal
- **Proposed by:** the human's note (drafted by the orchestrator)
- **What:** Rewrite "Project purpose" (the goal; the three products become the book, the practice project, and the harness with its dev agents). Under "Journal conventions", add book sections as living study notes with a logged revision history, the section pattern (question point, explanation, callouts, homework, evidence), and one section per session. Under "Who does what", the human does Piece I exercises with Claude Code. Every session ends with one process observation. Remove the radar throughout. This also shrinks the file, which every session loads into context.
- **Why and evidence:** See the direction entry above. `AGENTS.md` (about 10 KB) is loaded at the start of every session and still describes the radar, so until it changes every session starts with the wrong goal in context.
- **Status:** approved by the human in session (2026-12-19); applied on `day/2026-12-19-book`, merge pending their approval.

### 2026-12-19: `/day` writes one section per session
- **Proposed by:** the human's note (drafted by the orchestrator)
- **What:** `.claude/skills/day/SKILL.md`: the Planner picks the next section (open `/ask` questions first, then the book outline, then the stage TODO) and at most 3 tasks that build it. For a Piece I section the session starts by handing the human an exercise and then studies what happened. The Reporter writes or extends that section and a short changelog entry. Step 7 shows the section. The session ends with one process observation and any proposal.
- **Why and evidence:** See the direction entry above.
- **Status:** approved by the human in session (2026-12-19); applied on disk the same day (`.claude/` is untracked, so these edits are on no branch).

### 2026-12-19: Planner, Reporter and Scout roles for the book
- **Proposed by:** the human's note (drafted by the orchestrator)
- **What:** `.claude/agents/planner.md`: read open `/ask` questions and the book outline before the stage TODO, and name the target section. `.claude/agents/reporter.md`: becomes the book's author. It writes sections in the section pattern, carrying over the walkthrough, plain-explanation and big-picture rules, and writes the changelog entry; the radar pipeline map is dropped. `.claude/agents/scout.md`: drop the radar framing; it reads `sources.yaml` at update passes to keep sections current.
- **Why and evidence:** See the direction entry above.
- **Status:** approved by the human in session (2026-12-19); applied on disk the same day (`.claude/` is untracked, so these edits are on no branch).

### 2026-12-19: New `/ask` skill; `/note` can attach to a section; `/concept` writes into the book
- **Proposed by:** the human's note (drafted by the orchestrator)
- **What:** New `.claude/skills/ask/SKILL.md`: records the human's question in `documentation/questions.md` (open or answered, plus the section that answers it). The next session answers it as a subsection or as a *Question* callout. `.claude/skills/note/SKILL.md`: offer to attach the note to a book section as a *Your note* callout, in the human's words, as well as publishing it as a post. `.claude/skills/concept/SKILL.md`: drop the radar example.
- **Why and evidence:** The human: "ask is good, and note to have it added as one of those colored bubbles in books".
- **Status:** approved by the human in session (2026-12-19); applied on disk the same day (`.claude/` is untracked, so these edits are on no branch).

### 2026-12-20: Make the "web reader never touches code" boundary enforced by tools, not just by instructions
- **Proposed by:** planner
- **What:** In `.claude/agents/scout.md`, either drop `Write` and `Edit` from `tools` (the orchestrator then writes the briefing from the Scout's returned text), or keep them and add a PreToolUse hook that refuses any Scout write outside `journal/*-briefing*.md`. Separately, decide whether the Builder's `Bash` should be kept from reaching the network (for example a deny rule for `curl`/`wget` in `.claude/settings.local.json`, or running Builder commands only in a container with no network).
- **Why and evidence:** `AGENTS.md` says the Scout "can't ... edit code" and calls tool separation "a security boundary", but the Scout's front matter is `tools: Read, Grep, Glob, Write, Edit, WebSearch, WebFetch`, so it can write any file, code included; only its instructions stop it. The Builder has `Bash`, so "never reads the web" is also instruction-only. The section "How does a session in this lab work, and who does what?" (2026-12-20) has to say which half of the boundary is enforced and which is a promise. Protected files, so the human decides.
- **Status:** open

### 2026-12-20: Track `.claude/agents/` and `.claude/skills/` in git
- **Proposed by:** planner
- **What:** Remove `.claude/` (except `settings.local.json`) from `.git/info/exclude` and commit the agent and skill definitions, so changes to them go through `day/*` branches and the human's merge like every other protected file.
- **Why and evidence:** Three approved 2026-12-19 proposals say "applied on disk ... `.claude/` is untracked, so these edits are on no branch". The book's session section needs to quote and link the role definitions as evidence, and an untracked file has no commit to link and no history to review. Protected paths, so the human decides.
- **Status:** open

## Task log

<!-- One entry per task the Planner selected:
- YYYY-MM-DD · <task> · acceptance: <criteria> · result: accepted | rejected | carried over -->

Reset 2026-12-19 with the move to the study book; the radar-era entries are in git history.

- 2026-12-19 · [How do I read this book?] Task 1: the site builder loads sections from `book/` (front matter `title`, `piece`, `chapter`, `order`, `question`, `as_of`, `revised`, `authors`), renders each to `book/<slug>.html` in outline order with previous and next links, and fails the build on a section with missing or invalid front matter · acceptance: tests with "book" in their name show (a) two or three fixture sections render in (piece, chapter, order) order with correct previous/next links, the first with no previous and the last with no next; (b) a section missing front matter, or missing any required field, or with an unknown author, raises `SiteError` naming the file and field; (c) `outline.md`, `glossary.md` and `README.md` in `book/` are not loaded as sections; (d) an empty `book/` (only `outline.md`) still builds; `make check` passes · result: accepted after one revision (80dcb84, 34b6f16; the Stage 0 TODO item stays open because nothing ties front-matter numbers to `book/outline.md` yet)
- 2026-12-19 · [How do I read this book?] Task 2: callouts (`> [!note]`, `> [!watch-out]`, `> [!inside-claude-code]`, `> [!question]`, `> [!your-note]`) render with their own label and CSS class, and their content stays escaped · acceptance: tests with "callout" in their name show each of the five kinds renders as an element with class `callout callout-<kind>` and a visible label, the `[!kind]` marker no longer appears in the output, an ordinary blockquote is unchanged, an unknown `[!kind]` renders as a plain blockquote, and `<script>` plus a `javascript:` link inside a callout come out escaped / stripped; `style.css` has a rule per kind; `make check` passes · result: accepted (084f718; follow-up: a list right after the `[!kind]` line needs a blank `>` line, and trailing spaces after the marker leave a `<br>`)
- 2026-12-19 · [How do I read this book?] Task 3: a book index page (`book/index.html`) shows the outline (pieces, chapters, section questions) and marks which sections are written, linking those that are · acceptance: tests with "book_index" in their name show that, for a fixture outline and one fixture section whose `question` matches an outline entry, the index lists every outline heading and entry in order, links the written one to its page, marks the others as not yet written, and escapes HTML in outline text; the site navigation links to the book index; building the real repo produces `site/book/index.html`; `make check` passes · result: accepted after one revision (a2471f3, 9f8b9ac; a section named `index.md` now fails the build instead of being overwritten by the index)
- 2026-12-20 · [How does a session in this lab work, and who does what?] Task 1: the build ties sections to `book/outline.md`: every section's `question` must match an outline entry, and the sections' (piece, chapter, order) reading order must agree with the order of their entries in the outline; otherwise the build fails naming the file · acceptance: tests with "outline" in their name show (a) a fixture section whose question matches no outline entry raises `SiteError` naming the file and its question; (b) two fixture sections whose front-matter order is the reverse of their outline order raise `SiteError` naming both files; (c) sections in agreeing order build and keep their previous/next links; (d) an outline with entries but no sections still builds; (e) the real repo builds; the check compares relative order only, so it does not depend on how chapters are numbered; `make check` passes · result: accepted (0fcd349; evaluator ran `make test ARGS='-k outline'` 12 passed, `make check` 91 passed; minor gaps noted: duplicate outline questions and two sections sharing a question are not detected)
- 2026-12-20 · [How does a session in this lab work, and who does what?] Task 2: `book/glossary.md` renders to `site/book/glossary.html` through the same safe Markdown path, and the book index and every section page link to it · acceptance: tests with "glossary" in their name show (a) a fixture glossary renders to `book/glossary.html` with its terms; (b) `<script>` and a `javascript:` link inside it come out escaped / stripped; (c) the book index links to `glossary.html`; (d) a missing `glossary.md` still builds with no glossary link; (e) the real repo's build produces `site/book/glossary.html`; glossary.md is still not loaded as a section; `make check` passes · result: accepted (b9272bf; evaluator ran `make test ARGS='-k glossary'` 8 passed, `make check` 98 passed, and a real-repo build producing `book/glossary.html`; follow-up: the outline's "Glossary" entry still shows "not written yet")
- 2026-12-20 · [How does a session in this lab work, and who does what?] Task 3: the site's home page leads with the book (its title, the outline's written sections, a link to the book index), and journal posts move to a "Log" page at `log.html` linked from the nav · acceptance: tests with "home" or "log_page" in their name show (a) `index.html` contains a link to `book/` and links to each written section, and lists no post titles; (b) `log.html` lists every post with its date and summary, newest first, as the old home page did; (c) the nav has "Book" and "Log" links on every page; (d) the stale-practice warning still shows on the home page when a practice is stale; (e) post titles are still escaped on the log page; the feed is unchanged; `make check` passes · result: accepted (9d6cece; evaluator ran `make test ARGS='-k "home or log_page"'` 10 passed, `make check` 108 passed; feed diff empty)
