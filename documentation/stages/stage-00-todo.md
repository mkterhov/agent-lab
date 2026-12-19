# Stage 0 TODO

**Status:** current, approved by the human (2026-12-19).

Check an item only after its behavior was verified, and add the evidence (test name, command, result) under the section. The Planner picks the next tasks from here. Done before this stage (in git history): the site builder with safe rendering of untrusted content, `make check`, and `lab_harness.calls` with every stop reason handled.

## The book in the site

- [ ] Sections in `book/` render to pages, ordered by `book/outline.md`, with previous and next links (tests)
- [x] A book index page shows the outline: pieces, chapters, sections, and which are written yet (test)
- [x] The five callout kinds render with their own label and color; text inside them is still escaped (tests, including a `<script>` inside a callout)
- [ ] `book/glossary.md` renders, and `make check` fails on a section with missing front matter
- [ ] The site's home page leads with the book; journal posts move to a "Log" page

Evidence:

- Sections render in order, partial (80dcb84, branch `day/2026-12-19-3`): sections render in (piece, chapter, order) front-matter order with previous/next links, tested by `test_book_sections_render_in_outline_order_with_previous_and_next`, `test_book_skips_outline_glossary_and_readme`, `test_book_with_only_an_outline_builds`; bad front matter fails the build naming the file and field, tested by `test_book_section_without_front_matter_names_the_file`, `test_book_section_missing_a_required_field_names_file_and_field` (8 fields), `test_book_section_with_unknown_author_names_file_and_field`, `test_book_section_with_a_bad_value_names_file_and_field` (6 cases, including an empty `title` or `question`, added in the revision commit); the body is escaped (`test_book_section_body_is_escaped`). Nothing yet ties those numbers to `book/outline.md`, so the item stays open. The "fails on missing front matter" half of the glossary item is covered by these tests; the glossary page itself is not built yet, so that item stays open too.
- Callouts (branch `day/2026-12-19-3`): `> [!note]`, `[!watch-out]`, `[!inside-claude-code]`, `[!question]` and `[!your-note]` blockquotes render as `<blockquote class="callout callout-<kind>">` with a label paragraph (Note, Watch out, Inside Claude Code, Question, Your note) and the marker removed, via a treeprocessor inside `render_markdown`'s safe path. Tests: `test_callout_renders_with_class_and_label` (5 kinds), `test_callout_marker_on_its_own_paragraph_leaves_no_empty_paragraph`, `test_callout_marker_with_text_on_the_same_line`, `test_callout_ordinary_blockquote_is_unchanged`, `test_callout_unknown_kind_renders_as_plain_blockquote`, `test_callout_content_is_escaped` (`<script>` inside a callout), `test_callout_unsafe_link_is_stripped` (`javascript:` link), `test_callout_kinds_each_have_their_own_style` (one `style.css` rule and a distinct color per kind). `make test ARGS='-k callout'`: 12 passed; `make check`: ruff, format and mypy clean, 75 passed.
- Book index (branch `day/2026-12-19-3`): `load_outline` parses `book/outline.md` (`##` pieces, `###` chapters, `- ` entries, " · planned" stripped) and `templates/book_index.html` renders it to `site/book/index.html`; an entry links to its section when a section's `question` equals the entry text, otherwise it is marked "not written yet". The site navigation links to `book/`. Tests: `test_book_index_lists_every_heading_and_entry_in_order`, `test_book_index_links_the_written_entry_to_its_page`, `test_book_index_marks_the_other_entries_as_not_written_yet`, `test_book_index_escapes_html_in_outline_text` (`<script>` in an entry), `test_book_index_without_an_outline_still_builds`, `test_book_index_keeps_entries_before_the_first_heading`, `test_book_index_is_linked_from_the_site_navigation`, `test_book_index_of_the_real_repo_builds`, `test_book_index_rejects_a_section_named_index` (a `book/index.md` section fails the build naming the file instead of silently overwriting the index). `make test ARGS='-k book_index'`: 9 passed; `make check`: ruff, format and mypy clean, 84 passed; `make site` on the real repo wrote `site/book/index.html` with 28 entries, all "not written yet" (no sections exist yet).

## The practice project

- [ ] `practice/`: the expense splitter (or the human's choice) with its own tests, run by `make practice-test`
- [ ] `make exercise NAME=<nn-slug>` restores an exercise's starting state (test that it undoes changes)
- [ ] **Human task:** approve `practice/.claude/settings.json`, which denies reads of `evals/datasets/practice/`
- [ ] A check that a Claude Code session started in `practice/` can't read an answer key (recorded in the session log)

## Exercises

- [ ] Exercise 01: a vague bug report (context). Brief, starting state and answer key.
- [ ] Exercise 02: a small feature across several files (planning). Brief, starting state and answer key.
- [ ] Exercise 03: a refactor with a trap (checking output). Brief, starting state and answer key.
- [ ] **Human task:** approve the answer keys under `evals/datasets/practice/` (protected)

## Front matter

- [ ] Section "How to read this book": the pieces, the callouts, homework, and how `/ask` and `/note` feed back in
- [ ] Section "How a session works": the roles, the three kinds of session, and why the agent that reads the web never touches code
