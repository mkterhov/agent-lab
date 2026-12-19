# Stage 0 TODO

Check an item only after its behavior was verified, and add the evidence (test name, command, result) under the section. The Planner picks the next tasks from here.

## Toolchain

- [x] `make init` builds the dev image and writes `uv.lock`
- [x] `make check` passes (ruff, mypy, pytest)
- [ ] Credentials work inside the container (one live call through `make run`)

Evidence 2026-12-19: `make init` built the image and wrote `uv.lock`; `make check` passed (ruff clean, mypy 0 issues in 4 files, pytest 3 passed).

## Journal and daily cycle

- [x] Site builder renders posts, practice notes and concept notes, with an RSS feed and author bylines
- [ ] Untrusted content is safe on the site: raw HTML escaped, unsafe link schemes removed (tests)
- [ ] `make check` fails on an invalid post (unknown author or kind, missing front matter)
- [ ] GitHub Pages workflow publishes the site from `main` (needs the GitHub repo; human task)
- [ ] First `/day` cycle merged with the human's approval
- [ ] Three `/day` cycles merged; the Reporter's posts link the evidence for every task

Evidence 2026-12-19 (site builder): `tests/test_site.py::test_builds_index_posts_notes_and_feed` (posts, practice notes, RSS feed), `test_concept_notes_render_and_are_listed` (concept note renders to `concepts/<slug>.html` and is linked from `concepts/index.html`), `test_post_page_shows_each_author_with_their_kind` (each author's display name in the byline with class `author-human` or `author-agent`). The two new tests were seen to fail when the concept section and the byline class were broken on purpose, then pass on the reverted code. `make test ARGS='-k site'`: 15 passed, 5 deselected. `make check`: ruff clean, 23 files formatted, mypy 0 issues in 8 source files, pytest 20 passed.

## Harness and radar: single call

- [ ] Settings object reads `LAB_MODEL` and `LAB_EFFORT` from the environment and fails clearly when missing
- [ ] `ItemSummary` schema (pydantic) with unit tests for valid and invalid data
- [ ] Summarize a fixture article into `ItemSummary` using structured outputs
- [ ] `lab_harness.calls`: handle each stop reason explicitly; unit tests with a fake client cover `end_turn`, `max_tokens` and `refusal`

## Harness: observability

- [ ] `lab_harness.usage`: one JSON usage line per call: model, input, output, cache read and cache write tokens, estimated cost, latency
- [ ] Prices are passed in as configuration (the radar keeps them, with an as-of date)

## Harness and radar: tool loop

- [ ] `fetch_url` tool with a schema; fetch failures are returned as error tool results
- [ ] `lab_harness.loop`: manual loop with maximum iterations and a wall-clock timeout; tested with a fake client
- [ ] Parallel tool calls: all results returned in one user message (test)
- [ ] Fetched content is wrapped and labelled as untrusted data in the prompt

## Understanding

- [ ] Experiment: prompt caching on a repeated call; observed `cache_read_input_tokens` recorded and published
- [ ] Concept note: the agent loop, and what the Tool Runner, Agent SDK and Managed Agents each take over
- [ ] Concept note: least-privilege subagent roles, using `/day` as the example
- [ ] `lab_harness` README documents the Stage 0 API, with a short example of using it in another project
- [ ] **Human task:** label 5 radar summaries (good or bad, and why). These become the first Stage 1 eval cases.
