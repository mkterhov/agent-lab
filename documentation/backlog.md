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
- **Status:** approved by the human in session (2026-12-19); the `.claude/` edits are applied on disk (untracked), the concept note and this record are on `day/2026-12-19-bigpicture`.

### 2026-12-19: The lab becomes a study book (direction)
- **Proposed by:** the human, in their note [What I want from the lab](../journal/2026-12-19-what-i-want-from-the-lab.md) (drafted by the orchestrator)
- **What:** A book organized into pieces, chapters and sections becomes the main product on the site, and the build log shrinks to a changelog. Full design in `documentation/decisions/2026-12-19-the-lab-becomes-a-study-book.md`. This entry covers the direction; the protected-file changes are the entries below.
- **Why and evidence:** The human wants study notes to come back to, organized by topic like *Operating Systems: Three Easy Pieces*, and a reusable harness for their other projects. The three earlier build-log patches (walkthrough, Study, big picture) each answered one complaint without a shared design.
- **Status:** open

### 2026-12-19: `AGENTS.md` describes the book, the session pace and the human's architect role
- **Proposed by:** the human's note (drafted by the orchestrator)
- **What:** Under "Project purpose", the journal becomes "the book plus a changelog". Under "Journal conventions", add book sections as living study notes (revised, with every revision logged), the section pattern (crux, explanation, callouts, homework, evidence), and one section per session. Under "The daily cycle", each session ends with one process observation.
- **Why and evidence:** See the direction entry above.
- **Status:** open

### 2026-12-19: `/day` writes one section per session
- **Proposed by:** the human's note (drafted by the orchestrator)
- **What:** `.claude/skills/day/SKILL.md`: the Planner picks the next section (open `/ask` questions first, then the outline, then the stage TODO) and at most 3 tasks that build it. The Reporter writes or extends that section and a short changelog entry instead of a full build log. Step 7 shows the section. The session ends with one process observation and any proposal.
- **Why and evidence:** See the direction entry above.
- **Status:** open

### 2026-12-19: Planner and Reporter roles for the book
- **Proposed by:** the human's note (drafted by the orchestrator)
- **What:** `.claude/agents/planner.md`: read open `/ask` questions and the book outline before the stage TODO, and name the target section. `.claude/agents/reporter.md`: becomes the book's author. It writes sections in the crux, explanation, callouts, homework and evidence pattern; keeps the radar pipeline map and glossary as an appendix; and writes the changelog entry. The current build-log rules (walkthrough, plain explanations, big picture) carry over into the section format.
- **Why and evidence:** See the direction entry above.
- **Status:** open

### 2026-12-19: New `/ask` skill; `/note` can attach to a section
- **Proposed by:** the human's note (drafted by the orchestrator)
- **What:** New `.claude/skills/ask/SKILL.md`: records the human's question in `documentation/questions.md` (open or answered, plus the section that answers it). The next session answers it as a subsection or as a *Question* callout. `.claude/skills/note/SKILL.md`: offer to attach the note to a book section as a *Your note* callout, in the human's words, as well as publishing it as a post.
- **Why and evidence:** The human: "ask is good, and note to have it added as one of those colored bubbles in books".
- **Status:** open

## Task log

<!-- One entry per task the Planner selected:
- YYYY-MM-DD · <task> · acceptance: <criteria> · result: accepted | rejected | carried over -->

- 2026-12-19 · T1: Prove the site renders concept notes and author bylines; check off the site-builder TODO item · acceptance: tests show a concept note renders to `concepts/<slug>.html` and is listed in `concepts/index.html`, and a post page carries each author's display name with class `author-human` or `author-agent`; `make check` passes · result: accepted (Evaluator; `make check` 20 passed at the time)
- 2026-12-19 · T2: Close content-safety and validation test gaps; check off the untrusted-content and invalid-post TODO items · acceptance: `<script>` in title or summary escaped on post page, index and feed; `vbscript:` and `file:` links removed; missing required fields and invalid dates raise `SiteError` · result: accepted (Evaluator; `make check` 32 passed; fixed a raw `ValueError` on dates like `2026-13-45`)
- 2026-12-19 · T3: radar `Settings` loader for `LAB_MODEL` and `LAB_EFFORT` · result: carried over (day paused for the restructure; the next build day picks it from the TODO)
- 2026-12-19 (day 2, `day/2026-12-19-2`) · T1: radar `Settings` reads `LAB_MODEL` and `LAB_EFFORT` from an environment mapping and fails clearly when either is missing or empty · acceptance: `Settings.from_env({...})` returns both values; a missing or empty variable raises an error whose message names the variable; no model ID appears in logic; `make check` passes · result: accepted (commit 216ff66; Evaluator: all criteria met, `make check` 41 passed)
- 2026-12-19 (day 2) · T2: radar `ItemSummary` pydantic schema (title, summary, topics, claim type, evidence label, changes-practice yes/no with reason) with unit tests · acceptance: a valid dict validates; unknown evidence label, empty title, empty topics, missing reason and extra fields each raise `ValidationError`; `make check` passes · result: accepted (commit 150f780; Evaluator: all criteria met, `make check` 54 passed; open: whether structured outputs accept `minLength`/`minItems`, for the summarize task)
- 2026-12-19 (day 2) · T3: `lab_harness.calls` maps each stop reason to an explicit outcome; fake-client tests cover `end_turn`, `max_tokens`, `refusal` · acceptance: `end_turn` returns the text; `max_tokens` and `refusal` raise distinct exceptions carrying the stop reason; any other or unknown stop reason raises rather than passing silently; no network, no env reads; CHANGELOG entry and version bump to 0.2.0; boundary test still passes; `make check` passes · result: accepted (commit 7a412c6; Evaluator: all criteria met, `make check` 66 passed; optional follow-ups: `text_of`/`TRUNCATED` public without a direct test, `MessagesAPI` docstring)
