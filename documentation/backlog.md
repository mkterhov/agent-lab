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

## Task log

<!-- One entry per task the Planner selected:
- YYYY-MM-DD · <task> · acceptance: <criteria> · result: accepted | rejected | carried over -->

- 2026-12-19 · T1: Prove the site renders concept notes and author bylines; check off the site-builder TODO item · acceptance: tests show a concept note renders to `concepts/<slug>.html` and is listed in `concepts/index.html`, and a post page carries each author's display name with class `author-human` or `author-agent`; `make check` passes · result: accepted (Evaluator; `make check` 20 passed at the time)
- 2026-12-19 · T2: Close content-safety and validation test gaps; check off the untrusted-content and invalid-post TODO items · acceptance: `<script>` in title or summary escaped on post page, index and feed; `vbscript:` and `file:` links removed; missing required fields and invalid dates raise `SiteError` · result: accepted (Evaluator; `make check` 32 passed; fixed a raw `ValueError` on dates like `2026-13-45`)
- 2026-12-19 · T3: radar `Settings` loader for `LAB_MODEL` and `LAB_EFFORT` · result: carried over (day paused for the restructure; the next build day picks it from the TODO)
- 2026-12-19 (day 2, `day/2026-12-19-2`) · T1: radar `Settings` reads `LAB_MODEL` and `LAB_EFFORT` from an environment mapping and fails clearly when either is missing or empty · acceptance: `Settings.from_env({...})` returns both values; a missing or empty variable raises an error whose message names the variable; no model ID appears in logic; `make check` passes · result: accepted (commit 216ff66; Evaluator: all criteria met, `make check` 41 passed)
- 2026-12-19 (day 2) · T2: radar `ItemSummary` pydantic schema (title, summary, topics, claim type, evidence label, changes-practice yes/no with reason) with unit tests · acceptance: a valid dict validates; unknown evidence label, empty title, empty topics, missing reason and extra fields each raise `ValidationError`; `make check` passes · result: accepted (commit 150f780; Evaluator: all criteria met, `make check` 54 passed; open: whether structured outputs accept `minLength`/`minItems`, for the summarize task)
- 2026-12-19 (day 2) · T3: `lab_harness.calls` maps each stop reason to an explicit outcome; fake-client tests cover `end_turn`, `max_tokens`, `refusal` · acceptance: `end_turn` returns the text; `max_tokens` and `refusal` raise distinct exceptions carrying the stop reason; any other or unknown stop reason raises rather than passing silently; no network, no env reads; CHANGELOG entry and version bump to 0.2.0; boundary test still passes; `make check` passes · result: accepted (commit 7a412c6; Evaluator: all criteria met, `make check` 66 passed; optional follow-ups: `text_of`/`TRUNCATED` public without a direct test, `MessagesAPI` docstring)
