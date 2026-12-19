# Stage 0 TODO

**Status:** current, approved by the human (2026-12-19).

Check an item only after its behavior was verified, and add the evidence (test name, command, result) under the section. The Planner picks the next tasks from here. Done before this stage (in git history): the site builder with safe rendering of untrusted content, `make check`, and `lab_harness.calls` with every stop reason handled.

## The book in the site

- [ ] Sections in `book/` render to pages, ordered by `book/outline.md`, with previous and next links (tests)
- [ ] A book index page shows the outline: pieces, chapters, sections, and which are written yet (test)
- [ ] The five callout kinds render with their own label and color; text inside them is still escaped (tests, including a `<script>` inside a callout)
- [ ] `book/glossary.md` renders, and `make check` fails on a section with missing front matter
- [ ] The site's home page leads with the book; journal posts move to a "Log" page

Evidence:

- Sections render in order, partial (80dcb84, branch `day/2026-12-19-3`): sections render in (piece, chapter, order) front-matter order with previous/next links, tested by `test_book_sections_render_in_outline_order_with_previous_and_next`, `test_book_skips_outline_glossary_and_readme`, `test_book_with_only_an_outline_builds`; bad front matter fails the build naming the file and field, tested by `test_book_section_without_front_matter_names_the_file`, `test_book_section_missing_a_required_field_names_file_and_field` (8 fields), `test_book_section_with_unknown_author_names_file_and_field`, `test_book_section_with_a_bad_value_names_file_and_field` (6 cases, including an empty `title` or `question`, added in the revision commit); the body is escaped (`test_book_section_body_is_escaped`). Nothing yet ties those numbers to `book/outline.md`, so the item stays open. The "fails on missing front matter" half of the glossary item is covered by these tests; the glossary page itself is not built yet, so that item stays open too.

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
