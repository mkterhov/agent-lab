---
title: "How to read this book"
piece: 0
chapter: 0
order: 1
question: "How do I read this book?"
as_of: 2026-12-19
revised: [2026-12-19, 2026-12-20, 2026-12-21]
authors: [reporter]
---

## The question

How do I read this book?

## Where it fits

This is the first section of the front matter, so it builds on nothing. It is a reading guide: what the three pieces are, what the boxes in the margin mean, what to do with the homework, and how your own questions and notes get back into the text. The next section in the outline, "How does a session in this lab work, and who does what?", explains the machinery that writes these pages. This one only tells you how to use them.

## The explanation

### The shape of the book

The book is a set of study notes, not a story. You are meant to come back to a single section months later and find it still makes sense on its own. The outline lives in `book/outline.md` and is the table of contents. It has three **pieces** (the big parts), each split into **chapters**, each holding **sections**. One section answers one question.

| Piece | What it is for | Who does the work |
|---|---|---|
| I. Using Claude Code expertly | context and CLAUDE.md, planning, subagents, skills, hooks, MCP, checking the agent's output, how it works underneath | you do a planted exercise on the practice project; the session turns what happened into the section |
| II. Building your own dev agents | tools, the loop, evals, safety, plugging agents into other projects | agents build; you design and judge |
| III. Agents in products | later | |

Before the pieces comes the **front matter**: this section, the one about how a session works and the one about the practice project. Front matter has piece 0 and chapter 0, so it sorts first.

You can open the outline on the site at `book/` (the "Book" link in the top bar). Written sections are links; the rest are marked "not written yet". The book grows one section per session, so most of the outline is still empty and that is normal.

> [!note]
> Each outline entry is a question, not a topic. "Why have evals?" is a better way to find something than "Evals", because the section is built to answer exactly that. If the question you have is not in the outline, `/ask` adds it (below).

### How a page is put together

Every section has the same parts, in the same order, so you always know where to look:

1. **The question**: the crux, phrased the way you would ask it.
2. **Where it fits**: what it builds on and what comes next.
3. **The explanation**: from first principles, using real code and real sessions.
4. **Callouts** wherever they help (next part).
5. **Homework**: something to run.
6. **Check yourself**: two or three questions.
7. **Evidence**: the tests, commits and runs behind each claim.

Before any of that, each section file starts with **front matter**: a block of `key: value` lines between two `---` lines that the site builder reads. This section's own front matter is at the top of its file. The builder requires every field, and a missing or malformed one stops the build instead of publishing a broken page. Here is the list it checks, from `src/agent_lab/site.py`:

```python
SECTION_FIELDS = ("title", "piece", "chapter", "order", "question", "as_of", "revised", "authors")
# Files in book/ that sit beside the sections but are not sections themselves.
BOOK_NON_SECTIONS = frozenset({"outline.md", "glossary.md", "README.md"})
```

Two of those fields matter to you as a reader. `as_of` is the date the section was last checked against reality. A section about a Claude Code feature goes stale (the tool changes fast), so look at `as_of` before you trust it. `revised` is the list of days the section was changed; sections are living notes, and the session log for each of those days says what changed and why.

The book is read in the order of `(piece, chapter, order)`, and each page gets previous and next links:

```python
def load_sections(directory: Path, config: SiteConfig) -> list[Section]:
    """All sections in `directory`, in reading order: (piece, chapter, order), then slug."""
    ...
    return sorted(sections, key=lambda section: (section.position, section.slug))
```

> [!watch-out]
> The order comes from the numbers in each section's front matter, not from `book/outline.md`. The builder never reads the outline to sort. *Revised 2026-12-20:* the build now checks that the two agree, and fails naming the file if a section's question matches no outline entry or its reading order disagrees with the outline's (see [How a session works](how-a-session-works.html)). When this page was first written, nothing checked this.

### The callouts

A callout is a boxed paragraph with a label and a color. In Markdown it is an ordinary blockquote (lines starting with `>`) whose first line is a marker such as `[!note]`. There are five kinds, and the labels come from a fixed table in the site builder:

```python
CALLOUT_LABELS = {
    "note": "Note",
    "watch-out": "Watch out",
    "inside-claude-code": "Inside Claude Code",
    "question": "Question",
    "your-note": "Your note",
}
_CALLOUT_MARKER = re.compile(r"\A\[!([a-z-]+)\][ \t]*\n?")
```

You have already seen a note and a watch-out above. The other kinds look like this:

> [!inside-claude-code]
> Where the book describes a problem that Claude Code itself has to solve (for example, how it decides what to put in the model's context), this box says how the real tool handles it, so you can compare your own agent to it. These boxes carry an `as_of` risk: the tool changes, so check the section's date.

The fourth kind answers a question, as the next box shows.

> [!question]
> A question the text has just answered, written the way you might have asked it. If you skim a page, the question callouts are a quick index of what it settles.

The fifth kind, `your-note`, is reserved for you. Nothing an agent writes uses it. When you run `/note` and choose "a callout in a section", your exact words go into a box of that kind, with a date, and no agent edits it afterwards. Its syntax looks like this (shown here in a code block, so it does not render):

```markdown
> [!your-note]
> <the human's own words>
> — YYYY-MM-DD
```

So the rule of thumb is: if you see a "Your note" box, a human wrote it. Everything else in the book was written by an agent.

An unknown kind such as `[!danger]` is not an error; it renders as a plain blockquote. The builder does this by walking the finished page tree after Markdown has been parsed and escaped, so a callout gets its class and label but its content goes through exactly the same safety steps as any other text. This is the loop that does it:

```python
    def run(self, root: Element) -> None:
        # A list, because the loop changes the tree it walks.
        for quote in list(root.iter("blockquote")):
            first = quote[0] if len(quote) else None
            if first is None or first.tag != "p" or first.text is None:
                continue
            match = _CALLOUT_MARKER.match(first.text)
            if match is None or match.group(1) not in CALLOUT_LABELS:
                continue
            kind = match.group(1)
            first.text = first.text[match.end() :]
            if not first.text.strip() and len(first) == 0:
                quote.remove(first)
            quote.set("class", f"callout callout-{kind}")
            label = Element("p", {"class": "callout-label"})
            label.text = CALLOUT_LABELS[kind]
            quote.insert(0, label)
```

It is registered at priority 5, after inline parsing (20) and before the step that strips unsafe links (0). That ordering is the safety argument: the page text is already escaped when the callout sees it, and links inside a callout are still stripped afterwards. The alternative, matching the marker in the raw text before parsing, would have been simpler to write but would have let a marker inside bold text or a code span be treated as a callout, and would have put the new code ahead of the escaping.

> [!watch-out]
> Four authoring limits. The first two were found by the Evaluator during this session. A list right after the `[!kind]` line must have a blank `>` line between them, or the list is swallowed into the first paragraph. And trailing spaces after the marker leave a stray line break (`<br>`) at the top of the box. The other two were observed when the real page was built, and no unit test had caught them: callouts must be separated by ordinary text, because two callouts with only a blank line between them are joined into one blockquote and the second one's marker shows up as plain text inside the first box; and code fences do not work inside a callout, because the fence is printed as literal backticks and any `>` lines inside it are parsed as Markdown. To show code next to a callout, put the code block after the callout, at the top level.

Here is the list example from the first limit, shown as a top-level code block (the right way to show code beside a callout):

```markdown
> [!note]
>
> - first item
> - second item
```

This page follows its own advice: every callout above has a paragraph of text between it and the next one. The fix is in the content only. Making the builder split joined callouts and handle fences is a follow-up (see the session log).

### The homework, the check, and the evidence

**Homework** is something you run yourself, in three parts: the command, what to watch for (labelled **expected**, meaning what the author predicts, not what anyone has seen), and one way to break it on purpose. Breaking it teaches more than a clean run, because you see the error message and learn what the failure looks like. If a step costs money (a paid API call), it says so with an expected cost before you run it.

**Check yourself** is two or three questions with no answers given. Answer them before you go on.

**Evidence** is the part to be suspicious of. Every claim of success links to a test, a commit or a run, and carries one of four labels:

| Label | Meaning |
|---|---|
| `vendor-claim` | stated by the maker of the product in question |
| `practitioner-report` | independent practitioners, not measured here |
| `consensus` | several independent credible sources agree |
| `reproduced-here` | measured in this repo, with a link to the run |

Expected results and observed results are always labelled separately. If a section says "expected", nobody has run it yet.

### How your questions and notes come back in

Two commands let you write into the book's pipeline, and the Planner (the agent that chooses each session's section) treats both as its highest priority:

- `/ask <question>` records a question you do not understand, word for word, in `documentation/questions.md` with the status `open`. The next `/session` run answers it in the book, and then sets the record to `answered` with a link to the section. Your question is never rewritten. This is how a section you did not know to ask for gets added, anywhere in the outline.
- `/note` publishes something you wrote, in your words, either as a post in the journal or as a `your-note` callout inside a section. If your note gives direction ("do this next"), the Planner reads it first. If it asks to change a protected file, it becomes a proposal for you to approve.

Both commands only record what you said. The agents answer questions and carry out direction; they do not edit your words.

## Homework

Run the book locally, which makes no API calls and costs nothing:

```bash
make site
make serve
```

Then open `http://localhost:8000/book/` (needs Docker).

**Observed in the built HTML** (the orchestrator inspected `site/book/how-to-read-this-book.html` after `make site`; not viewed in a browser, and `make serve` was not run): the "Book" link exists in the nav. The index links this section and marks 27 other entries "not written yet". Callout boxes for note, watch-out and inside-claude-code carry their classes.

**Expected (not yet observed):** the callouts have different colors in a browser, and `make serve` serves the page at that address. Opening this section shows a reviewed date, the question under the title, and no previous link, because this is the first section.

**Break it on purpose:** copy this section to `book/scratch.md`, delete the `question:` line from its front matter, and run `make site`. Expected: the build stops with an error that names `book/scratch.md` and the field `'question'`, and no half-built site is published. Then restore the line but change the question text by one word. *Revised 2026-12-20:* the build now fails too, naming the file and saying the question matches no entry in `book/outline.md` (expected, not run by the Reporter); when this page was written, the build succeeded and the index entry simply lost its link. Delete `book/scratch.md` afterwards.

## Check yourself

1. What are the three pieces, and which one is mostly about work you do with Claude Code rather than work the agents do?
2. You see a "Your note" box in a section. Who wrote it, and who is allowed to change it?
3. A section says a result is "expected". What does that tell you, and where would you look to find out whether it was ever observed?

## Evidence

All of this was built in session 2026-12-19 (branch `day/2026-12-19-3`), and `make check` ran by the Evaluator reported 84 tests passing, with ruff and mypy clean (`reproduced-here`).

- Sections render in `(piece, chapter, order)` order with previous and next links, and bad front matter fails the build naming the file and field: commits 80dcb84 and 34b6f16, tests `test_book_sections_render_in_outline_order_with_previous_and_next`, `test_book_section_missing_a_required_field_names_file_and_field`, `test_book_section_with_a_bad_value_names_file_and_field` (`reproduced-here`). The first verdict was "revise" because the TODO claimed ordering "by `book/outline.md`" while the code never reads the outline; the claim was corrected and the TODO item stays open.
- The five callout kinds render with class, label and escaped content: commit 084f718, tests `test_callout_renders_with_class_and_label`, `test_callout_content_is_escaped`, `test_callout_unsafe_link_is_stripped`; the Evaluator also fed 18 crafted inputs (a marker next to an `<img onerror>`, inside bold, code spans, fences, capitals, nested quotes) and found no injection (`reproduced-here`). The colors were checked only by a test that each kind has a distinct CSS value, not in a browser (not observed).
- The book index is built from the outline, links written sections and marks the rest: commits a2471f3 and 9f8b9ac, tests `test_book_index_links_the_written_entry_to_its_page`, `test_book_index_rejects_a_section_named_index` (`reproduced-here`). Known limits: outline text is shown as plain text (backticks appear literally), non-entry lines such as "Not outlined yet." are dropped, and a section whose question matches no entry does not appear on the index.
- The `/ask` and `/note` behaviour described above comes from `.claude/skills/ask/SKILL.md` and `.claude/skills/note/SKILL.md`. No `/ask` or `/note` has been run yet in this repo, so how it works in practice is expected, not observed.
- Real-build inspection: after `make site` and `make check` (84 passed), the orchestrator inspected `site/book/how-to-read-this-book.html` (`reproduced-here`, this session). It found the Book nav link, the index linking this section with 27 other entries "not written yet", and the callout classes for note, watch-out and inside-claude-code. It also found two rendering problems in the first draft of this page: an `[!inside-claude-code]` callout followed by `[!question]` after only a blank line became one blockquote with the question marker as plain text, and a ```markdown fence inside a watch-out rendered as a literal paragraph while the `> > [!note]` example inside it became a real nested Note callout. Task 2's tests and Evaluator did not cover either case. This page's content was changed to avoid both; the builder was not changed.
- No one has viewed these rendered pages in a browser yet, so colors are not observed, and `make serve` was not run.
