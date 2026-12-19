# Stage 0 TODO

> **Superseded (2026-12-19).** The radar is retired; the Planner must not pick tasks from this file. Its evidence for the site builder and the harness's stop-reason handling still stands. A new first-stage TODO replaces it after the proposals in `documentation/backlog.md` are approved.

Check an item only after its behavior was verified, and add the evidence (test name, command, result) under the section. The Planner picks the next tasks from here.

## Toolchain

- [x] `make init` builds the dev image and writes `uv.lock`
- [x] `make check` passes (ruff, mypy, pytest)
- [ ] Credentials work inside the container (one live call through `make run`)

Evidence 2026-12-19: `make init` built the image and wrote `uv.lock`; `make check` passed (ruff clean, mypy 0 issues in 4 files, pytest 3 passed).

## Journal and daily cycle

- [x] Site builder renders posts, practice notes and concept notes, with an RSS feed and author bylines
- [x] Untrusted content is safe on the site: raw HTML escaped, unsafe link schemes removed (tests)
- [x] `make check` fails on an invalid post (unknown author or kind, missing front matter)
- [ ] GitHub Pages workflow publishes the site from `main` (needs the GitHub repo; human task)
- [ ] First `/day` cycle merged with the human's approval
- [ ] Three `/day` cycles merged; the Reporter's posts link the evidence for every task

Evidence 2026-12-19 (site builder): `tests/test_site.py::test_builds_index_posts_notes_and_feed` (posts, practice notes, RSS feed), `test_concept_notes_render_and_are_listed` (concept note renders to `concepts/<slug>.html` and is linked from `concepts/index.html`), `test_post_page_shows_each_author_with_their_kind` (each author's display name in the byline with class `author-human` or `author-agent`). The two new tests were seen to fail when the concept section and the byline class were broken on purpose, then pass on the reverted code. `make test ARGS='-k site'`: 15 passed, 5 deselected. `make check`: ruff clean, 23 files formatted, mypy 0 issues in 8 source files, pytest 20 passed.

Evidence 2026-12-19 (untrusted content): `tests/test_site.py::test_raw_html_from_fetched_content_is_escaped` (Markdown body), `test_script_in_title_and_summary_is_escaped_everywhere` (a `<script>` in front-matter title and summary comes out escaped in the post page's `<h1>` and `<title>`, in the index card's link and summary, and in `feed.xml`, where the item still has only its five expected children and the text round-trips), `test_unsafe_link_schemes_are_removed` (javascript:, data:) and `test_vbscript_and_file_links_are_removed` (vbscript:, file:, mixed case). The new tests were seen to fail with autoescape switched off, with autoescape limited to HTML (feed only), and with vbscript and file dropped from `UNSAFE_SCHEMES`, then pass on the reverted code.

Evidence 2026-12-19 (invalid posts): `test_invalid_posts_fail_the_build` (unknown author, unknown kind), `test_post_without_front_matter_fails`, `test_post_missing_a_required_field_names_it` (one case each for title, date, kind and authors, matching `missing '<field>'`), `test_post_with_invalid_date_fails` (`yesterday`, `2026-13-45`, `19/12/2026`), and `test_real_journal_builds`, which builds the repo's own journal inside `make check`. `2026-13-45` first failed with a raw `ValueError` from PyYAML, which parses date-shaped values before the builder sees them, so `_split_front_matter` now turns that into a `SiteError`. The new tests were seen to fail with the required-field check removed, with that `ValueError` not caught, and with `_as_date` not catching bad strings, then pass on the reverted code. `make test ARGS='-k site'`: 27 passed, 5 deselected. `make check`: ruff clean, 23 files formatted, mypy 0 issues in 8 source files, pytest 32 passed.

## Harness and radar: single call

- [x] Settings object reads `LAB_MODEL` and `LAB_EFFORT` from the environment and fails clearly when missing
- [x] `ItemSummary` schema (pydantic) with unit tests for valid and invalid data
- [ ] Summarize a fixture article into `ItemSummary` using structured outputs
- [x] `lab_harness.calls`: handle each stop reason explicitly; unit tests with a fake client cover `end_turn`, `max_tokens` and `refusal`

Evidence 2026-12-19 (settings): `src/agent_lab/settings.py` adds `Settings.from_env(env)` (mapping, defaults to `os.environ`) and `SettingsError`. Tests in `tests/test_settings.py`, all passing explicit dicts with made-up values and never reading the real environment or `.env`: `test_settings_from_env_reads_model_and_effort`, `test_settings_missing_model_names_it`, `test_settings_missing_effort_names_it`, and `test_settings_blank_value_counts_as_missing` (empty, spaces, tab-newline, for each variable). The tests first failed at collection because the module did not exist. With the implementation broken on purpose they failed as expected: no `.strip()` (4 failed, the whitespace cases), the empty check removed (8 failed), the variable name dropped from the message (8 failed), `effort` reading `LAB_MODEL` (5 failed); each passed again on the reverted code. `make test ARGS='-k settings'`: 9 passed, 32 deselected. `make check`: ruff clean, 24 files formatted, mypy 0 issues in 10 source files, pytest 41 passed.

Evidence 2026-12-19 (ItemSummary): `src/agent_lab/schemas.py` adds `ItemSummary` (`extra="forbid"`) with non-empty, whitespace-stripped `title`, `summary`, `changes_practice_reason` and topic strings; a non-empty `topics` list; `claim_type` closed to `announcement | technique | measurement | opinion | incident`; `evidence_label` closed to the four `AGENTS.md` labels; `changes_practice: bool`. "One paragraph" is enforced as "no blank line in the summary". Tests in `tests/test_item_summary.py`: `test_item_summary_valid_dict_round_trips`, `test_item_summary_unknown_evidence_label_fails`, `test_item_summary_unknown_claim_type_fails`, `test_item_summary_empty_title_fails` (empty, spaces, newline), `test_item_summary_empty_topics_list_fails`, `test_item_summary_empty_topic_string_fails`, `test_item_summary_missing_reason_fails`, `test_item_summary_empty_reason_fails`, `test_item_summary_extra_field_fails`, `test_item_summary_two_paragraph_summary_fails`, and `test_item_summary_json_schema_lists_fields_and_closed_sets` (smoke test of `model_json_schema()`: all fields required, `additionalProperties: false`, both enums present). The tests first failed at collection because the module did not exist. With each constraint broken on purpose the matching tests failed: `evidence_label` as `str` (2 failed), `claim_type` as `str` (2), extra fields ignored (2), no `min_length` on strings (5), no whitespace stripping (3), empty `topics` allowed (1), reason optional (2), paragraph check off (1); all passed again on the reverted code. `make test ARGS='-k item_summary'`: 13 passed, 41 deselected. `make check`: ruff clean, 26 files formatted, mypy 0 issues in 12 source files, pytest 54 passed.

Evidence 2026-12-19 (stop reasons): `packages/harness/src/lab_harness/calls.py` adds `call(client, *, model, messages, max_tokens) -> CallResult(text, stop_reason)` and the `StopReasonError` family. The stop reasons were read from the installed SDK in the container (anthropic 2.23.0, `anthropic.types.StopReason`): `end_turn`, `max_tokens`, `stop_sequence`, `tool_use`, `pause_turn`, `refusal`, `model_context_window_exceeded`. `end_turn` returns; `max_tokens` and `model_context_window_exceeded` raise `TruncatedResponse` with the partial text; `refusal` raises `Refused`; everything else (`tool_use`, `pause_turn`, `stop_sequence`, `None`, unknown strings) raises `UnhandledStopReason` naming it. Tests in `packages/harness/tests/test_calls.py` use a small fake client: `test_stop_reason_end_turn_returns_text_and_stop_reason`, `test_stop_reason_end_turn_ignores_non_text_blocks`, `test_stop_reason_max_tokens_raises_truncated_with_partial_text`, `test_stop_reason_context_window_exceeded_raises_truncated`, `test_stop_reason_refusal_raises_refused`, `test_stop_reason_unhandled_raises_and_names_it` (5 cases), `test_stop_reason_errors_share_one_base_class`; a `TYPE_CHECKING` block makes mypy check that `anthropic.Anthropic` fits the `Client` protocol. `test_boundary.py::test_version_matches_pyproject` checks `__version__` (now 0.2.0) against `pyproject.toml`. The tests first failed at collection because the module did not exist. With each branch broken on purpose the matching tests failed: text blocks joined with a space (1 failed), `max_tokens` not treated as truncation (1), context window not treated as truncation (1), refusal branch removed (1), unhandled reasons returned instead of raised (5), stop reason left out of the error message (5), partial text dropped from `TruncatedResponse` (2), an extra required argument in the protocol (mypy: 4 errors), `__version__` out of step with `pyproject.toml` (1); all passed again on the reverted code. `make test ARGS='-k stop_reason'`: 11 passed, 55 deselected. `make test ARGS='-k boundary'`: 3 passed, 63 deselected. `make check`: ruff clean, 28 files formatted, mypy 0 issues in 14 source files, pytest 66 passed.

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
