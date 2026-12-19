---
title: "How to read this book: sections, callouts and a book index"
date: 2026-12-19
kind: build-log
authors: [reporter]
summary: "The site now renders book sections in order, shows five callout kinds, and has a book index, and the first section explains how to read it all."
tags: [book, site, callouts, front-matter]
---

**Section:** [How to read this book](../book/how-to-read-this-book.md) (new)

## What happened

**Task 1: sections render in order.** Commits 80dcb84 and 34b6f16. Sections in `book/` load with required front matter, render to `book/<slug>.html` in `(piece, chapter, order)` order with previous and next links, and a bad or missing field fails the build naming the file and field. Verdict: revise, then accepted. 20 `book` tests. The tests show the order comes from the front-matter numbers; they do not show any link to `book/outline.md`.

**Task 2: callouts.** Commit 084f718. Five kinds render as `<blockquote class="callout callout-<kind>">` with a label, through a Markdown treeprocessor that runs after inline parsing and before link stripping. Accepted on the first pass. 12 callout tests. The Evaluator ran 18 crafted inputs and found no injection. Colors were checked only as "each kind has a distinct CSS value", not in a browser.

**Task 3: book index.** Commits a2471f3 and 9f8b9ac. `book/index.html` is built from `book/outline.md` and links a section when its `question` equals the outline entry exactly; the nav has a "Book" link; `site.yaml` `current_stage` was corrected to "Stage 0: The ground to learn on". Verdict: revise, then accepted. Known limits: outline text is plain escaped text, non-entry lines are dropped, a section matching no entry doesn't appear, and exact matching is brittle.

**The section.** `book/how-to-read-this-book.md` covers the pieces, the section pattern, front matter, the callouts (four live, `your-note` explained and shown only in a code block), homework, evidence labels, and how `/ask` and `/note` feed back. `book/glossary.md` was created (not loaded as a section, not rendered yet). Evidence: `make check` run by the Evaluator this session, 84 passed, ruff and mypy clean. The Reporter did not re-run it.

**Real-build check and fix.** After `make site` and `make check` (84 passed), the orchestrator inspected `site/book/how-to-read-this-book.html` (`reproduced-here`). Two rendering problems appeared: adjacent callouts separated only by a blank line merged into one blockquote, and a code fence inside a callout was not code (its `> > [!note]` example became a real nested callout). The section was revised: text now separates callouts, the example is a top-level code block, and both limits are in the callout watch-out. The builder was not changed.

## What didn't work

- Both revisions were real catches. Task 1's TODO tick said "ordered by `book/outline.md`" but the code never reads the outline; the claim was withdrawn and the item stays open. Task 3 silently overwrote a `book/index.md` section with the index; it now fails the build.
- Task 2's callouts accepted with 12 tests and 18 crafted inputs, yet two limits (adjacent callouts merge; fences inside a callout) were missed by both its tests and its Evaluator. Building a real page caught them.
- No one has viewed the rendered pages in a browser. Colors and `make serve` stay expected; the Book link, index entries and callout classes are observed in the built HTML.
- `/ask` and `/note` are described from their skill files; neither has been run in this repo yet.

## Process observation

Unit tests on fixtures passed every time, and each real gap was found by something else: the Evaluator caught a tick that claimed more than the code did and a file-name collision, and then building the real section page caught two callout limits that 12 callout tests and 18 crafted inputs had missed, because none put two callouts side by side or a fence inside one. Fixtures only test the cases someone thought of; the real content was the only input nobody had designed. Evidence: the two revise verdicts (commits 34b6f16, 9f8b9ac) and the orchestrator's inspection of the built page.

## Waiting for you

- The merge of `day/2026-12-19-3` into `main`.
- Next session, a task for the builder: make `_Callouts` split a merged blockquote at a later paragraph that starts with a `[!kind]` marker, and either handle or reject code fences inside callouts, with tests for two adjacent callouts and for a fence inside one. Until then the section's authoring advice is the workaround.
- The practice project's app: the expense splitter, or your own choice.
- How chapters are numbered across pieces (the outline numbers chapters 1 to 12 across pieces, while front matter uses chapter 0), and whether the builder should check front-matter order against `book/outline.md`. This is the open Stage 0 TODO item.
