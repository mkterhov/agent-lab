# Stage 0 TODO

**Status:** current, approved by the human (2026-12-19).

Check an item only after its behavior was verified, and add the evidence (test name, command, result) under the section. The Planner picks the next tasks from here. Done before this stage (in git history): the site builder with safe rendering of untrusted content, `make check`, and `lab_harness.calls` with every stop reason handled.

## The book in the site

- [x] Sections in `book/` render to pages, ordered by `book/outline.md`, with previous and next links (tests)
- [x] A book index page shows the outline: pieces, chapters, sections, and which are written yet (test)
- [x] The five callout kinds render with their own label and color; text inside them is still escaped (tests, including a `<script>` inside a callout)
- [x] `book/glossary.md` renders, and `make check` fails on a section with missing front matter
- [x] The site's home page leads with the book; journal posts move to a "Log" page

Evidence:

- Sections render in order, partial (80dcb84, branch `day/2026-12-19-3`): sections render in (piece, chapter, order) front-matter order with previous/next links, tested by `test_book_sections_render_in_outline_order_with_previous_and_next`, `test_book_skips_outline_glossary_and_readme`, `test_book_with_only_an_outline_builds`; bad front matter fails the build naming the file and field, tested by `test_book_section_without_front_matter_names_the_file`, `test_book_section_missing_a_required_field_names_file_and_field` (8 fields), `test_book_section_with_unknown_author_names_file_and_field`, `test_book_section_with_a_bad_value_names_file_and_field` (6 cases, including an empty `title` or `question`, added in the revision commit); the body is escaped (`test_book_section_body_is_escaped`). Nothing yet ties those numbers to `book/outline.md`, so the item stays open. The "fails on missing front matter" half of the glossary item is covered by these tests; the glossary page itself is not built yet, so that item stays open too.
- Callouts (branch `day/2026-12-19-3`): `> [!note]`, `[!watch-out]`, `[!inside-claude-code]`, `[!question]` and `[!your-note]` blockquotes render as `<blockquote class="callout callout-<kind>">` with a label paragraph (Note, Watch out, Inside Claude Code, Question, Your note) and the marker removed, via a treeprocessor inside `render_markdown`'s safe path. Tests: `test_callout_renders_with_class_and_label` (5 kinds), `test_callout_marker_on_its_own_paragraph_leaves_no_empty_paragraph`, `test_callout_marker_with_text_on_the_same_line`, `test_callout_ordinary_blockquote_is_unchanged`, `test_callout_unknown_kind_renders_as_plain_blockquote`, `test_callout_content_is_escaped` (`<script>` inside a callout), `test_callout_unsafe_link_is_stripped` (`javascript:` link), `test_callout_kinds_each_have_their_own_style` (one `style.css` rule and a distinct color per kind). `make test ARGS='-k callout'`: 12 passed; `make check`: ruff, format and mypy clean, 75 passed.
- Book index (branch `day/2026-12-19-3`): `load_outline` parses `book/outline.md` (`##` pieces, `###` chapters, `- ` entries, " · planned" stripped) and `templates/book_index.html` renders it to `site/book/index.html`; an entry links to its section when a section's `question` equals the entry text, otherwise it is marked "not written yet". The site navigation links to `book/`. Tests: `test_book_index_lists_every_heading_and_entry_in_order`, `test_book_index_links_the_written_entry_to_its_page`, `test_book_index_marks_the_other_entries_as_not_written_yet`, `test_book_index_escapes_html_in_outline_text` (`<script>` in an entry), `test_book_index_without_an_outline_still_builds`, `test_book_index_keeps_entries_before_the_first_heading`, `test_book_index_is_linked_from_the_site_navigation`, `test_book_index_of_the_real_repo_builds`, `test_book_index_rejects_a_section_named_index` (a `book/index.md` section fails the build naming the file instead of silently overwriting the index). `make test ARGS='-k book_index'`: 9 passed; `make check`: ruff, format and mypy clean, 84 passed; `make site` on the real repo wrote `site/book/index.html` with 28 entries, all "not written yet" (no sections exist yet).

## The practice project

- [x] `practice/`: the expense splitter (or the human's choice) with its own tests, run by `make practice-test`
  - The human chose the expense splitter (session 2026-12-20).
- [x] `make exercise NAME=<nn-slug>` restores an exercise's starting state (test that it undoes changes)
  - Replaced by the decision [Exercises run outside the lab](../decisions/2026-12-20-exercises-run-outside-the-lab.md); this item stays checked for its old behavior (0cc4bfc). Reworded 2026-12-21 with the human's approval.
- [x] `make exercise NAME=<nn-slug>` creates an exercise's folder outside the lab with a one-commit history (tests)
  - Built in 5568a12 and 88b823d (39 exercise tests, 8 of 8 mutants killed), wired to `make` in b7414c8. Checked 2026-12-21 on `01-vague-bug` (6487d53): the Evaluator's `make exercise NAME=01-vague-bug` with a scratch `LAB_PRACTICE_DIR` exited 0; the folder had `EXERCISE.md`, a `.claude/settings.json` with 6 deny rules (3 for the lab path, 3 for the transcript folder), no `exercises/`, `AGENTS.md` or `CLAUDE*.md`, one commit, clean status, and no trace of the start hash (`reproduced-here`).
- [x] `make grade NAME=<nn-slug>` runs hidden tests on a copy of the exercise folder (tests)
  - Built in 896f33d and f701b0f (42 grade tests, 5 of 5 mutants killed), wired in b7414c8. Checked 2026-12-21 on `01-vague-bug` (029ce3a): start state "not passed, 3 of 6" (make exit 2, grader exit 1); with the reference patch "passed, 6 of 6"; a sorted listing of every file with sha256 (148 lines, `.git` included) identical before and after each of three grades; the Evaluator's own differently placed fix also passed 6 of 6; nothing collected under `evals/`; `make check` 192 passed (`reproduced-here`).
- [x] **Human task:** approve `evals/graders/practice/exercise-settings.json`, the settings template for exercise folders (approved in principle 2026-12-21; draft approved by the human and written verbatim on `session/2026-12-21-exercise-settings`, 2026-12-21)
- [ ] A session started in an exercise folder can't read the lab (canary check, recorded in the session log)

Evidence:

- Expense splitter (branch `day/2026-12-20-2`, 8b12577; numbers confirmed by the Evaluator's own run, 2026-12-20): `practice/splitter/` (money, ledger, store, cli; standard library only) with `practice/tests/` (67 tests, from 4 files). `make practice-test` runs `pytest` from `practice/`, whose `pytest.ini` makes it the rootdir: 67 passed. Covered: an uneven split adds up exactly (`test_uneven_split_adds_up_exactly_to_the_expense`, `test_even_split_parts_differ_by_at_most_one_cent`, 35 cases), balances sum to zero (`test_balances_sum_to_zero`), a settle-up plan clears every balance (`test_settle_up_plan_clears_every_balance`). Walled off: `tests/test_practice_boundary.py` checks no file under `practice/` imports `agent_lab` or `lab_harness`, and that the lab's pytest `testpaths` do not include `practice/`; ruff excludes `practice/` (`extend-exclude`), and mypy's `files` list never included it. `uv run pytest --collect-only -q` in the container (what `make test` runs) lists 0 `practice/` tests. `make check`: ruff and format clean, mypy clean, 111 passed.
- `make exercise` (branch `day/2026-12-20-2`, 0cc4bfc, evaluated 2026-12-20): `src/agent_lab/exercise.py` restores `practice/` from the commit named in `practice/exercises/<nn-slug>/start` (`git archive` into a scratch folder, then clears `practice/` except `exercises/` and `.claude/` and copies the tree in); git added to the image. Tests in `tests/test_exercise.py` on fixture git repos: edits, stray and ignored files undone byte-for-byte; nothing outside `practice/` (including `.git/`) changes; an unknown or malformed NAME fails listing the exercises; an audit hook plus `chmod 000` shows `evals/` is never read. `make test ARGS='-k exercise'`: 9 passed; `make check`: 120 passed; `make practice-test`: 67 passed; `make exercise NAME=nope` on the real repo exits non-zero with "Exercises: none yet". Evaluator's mutants: 6 of 7 killed; the survivor (the copy step's skip of kept folders) needs a fixture start commit that contains `practice/exercises/`. Not yet run: a restore of a real exercise (none exists).

## Exercises

- [x] Exercise 01: a vague bug report (context). Brief, starting state and answer key.
  - Brief and `start` file 6487d53, start commit c148c3b, restore 5f1e656, key written unread with the human's approval 5f5fced, first real grade 029ce3a (`reproduced-here`, the Evaluator's re-runs; numbers above). Not yet done by the human; the answer-key approval item below stays open, because the human approved writing the key unread, not its content.
- [ ] Exercise 02: a small feature across several files (planning). Brief, starting state and answer key.
- [ ] Exercise 03: a refactor with a trap (checking output). Brief, starting state and answer key.
- [ ] **Human task:** approve the answer keys under `evals/datasets/practice/` (protected)

## Front matter

- [x] Section "How to read this book": the pieces, the callouts, homework, and how `/ask` and `/note` feed back in
- [x] Section "How a session works": the roles, the three kinds of session, and why the agent that reads the web never touches code

Evidence (session 2026-12-20, branch `day/2026-12-20`; counts are the Evaluators' reports, not re-run by the Reporter):

- Sections ordered by the outline (0fcd349): `check_sections_follow_outline` fails the build naming the file when a section's question matches no outline entry or its reading order disagrees with the outline's; tests with "outline" in their name (`test_outline_rejects_a_section_whose_question_is_not_in_it`, `test_outline_rejects_sections_in_the_reverse_of_its_order`, `test_outline_of_the_real_repo_matches_its_sections`, and others). `make test ARGS='-k outline'`: 12 passed; `make check`: 91 passed. Not detected: duplicate outline questions, and two sections sharing a question. A section with no `outline.md` now fails the build.
- Glossary (b9272bf): `load_glossary` renders `book/glossary.md` through the safe Markdown path to `site/book/glossary.html`, linked from the book index and every section page; tests with "glossary" in their name, including `test_glossary_escapes_script_and_strips_javascript_links` and `test_glossary_of_the_real_repo_renders`. `make test ARGS='-k glossary'`: 8 passed; `make check`: 98 passed; a real-repo build produced `book/glossary.html`. The "fails on missing front matter" half is covered by the earlier tests listed under "Sections render in order". The outline's "Glossary" entry still shows "not written yet" on the book index (follow-up).
- Home page leads with the book (9d6cece): `index.html` links to `book/` and each written section and lists no posts; posts moved to `log.html`; nav has Book and Log on every page; feed unchanged. `make test ARGS='-k "home or log_page"'`: 10 passed; `make check`: 108 passed.
- Front-matter sections: "How to read this book" was written on `main` at 22362fd (session log `journal/2026-12-19-how-to-read-this-book.md`). "How a session works" is `book/how-a-session-works.md` (this session), whose question the build now checks against the outline.
