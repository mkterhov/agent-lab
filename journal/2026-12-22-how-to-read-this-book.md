---
title: "How to read this book: glossary link and callout marker fixes"
date: 2026-12-22
kind: build-log
authors: [reporter]
summary: "The reader can now learn why the book index missed the glossary and why a list after a callout marker used to break, and how each was fixed."
tags: [book, site-builder, callouts, backlog]
---

**Section:** [How do I read this book?](../book/how-to-read-this-book.md) (revised)

## What happened

**Task 1, glossary link (ad5eb66, accepted).** The index marks an outline entry as written by matching it to a section's question. The glossary is an appendix and has no question, so it always showed "not written yet". `OutlineEntry.names_glossary` (a substring test on the file name in the entry) and one template branch fix it. Five tests; the first run failed 2 for the intended reason, then 23 passed. The Evaluator re-ran the selection (23 passed), `make site` (line 100 of `site/book/index.html` links `/book/glossary.html`) and `make check` (197 passed), and killed both of its mutants (removing the branch, dropping the glossary-exists check). It does not show how the link looks in a browser.

**Task 2, callout marker lines (9e774e2, accepted).** A preprocessor, `_CalloutMarkerLines`, runs on raw lines at priority 20 (below `fenced_code` at 25), strips trailing spaces from a lone known marker and adds a blank `>` line when quoted content follows. Before the fix 2 of 3 new tests failed; after it `-k callout` passed (15) and `make check` passed (200). The real page had 6 callout labels before and after. The Evaluator probed `~~~` fences, indented code, capitals, inline code and nested quotes with no false callout, and found 2 of 49 Markdown files render differently (marker text in its own `<p>`, same look and counts). Priority 30 and a missing blank line were caught as mutants. It does not show how the page looks in a browser.

**Backlog item 3 (Makefile)** was not built: the Planner read the Makefile and found it done in b7414c8, and the symlink guard protects nothing now because `agent_lab.exercise` writes nothing under `practice/`. Item 4 moved to a new proposal. The original proposal is marked done in `documentation/backlog.md`.

## What didn't work

- The Evaluator found a regression in Task 2: a fence inside a blockquote callout, with a marker line inside it, now renders as literal backticks where before it became inline code by accident. No page triggers it, so it was accepted and recorded.
- The older bug, two callouts separated by a blank line merging into one box, is still there, visible in `book/how-a-session-works.md` and `book/the-practice-project.md`. Both limits are in the new backlog proposal "Callouts: split joined callouts, and skip quoted fences".
- Surviving mutants: dropping the known-kinds check survives, so the claim "unknown kinds are untouched" has no test; dropping `rstrip` survives harmlessly.
- Glossary link text shows the outline's backticks verbatim, and the index links the glossary twice.

## Process observation

The label-count check in Task 2's criteria (6 labels before and after) passed while the page's markup had changed in two other files; only the Evaluator's run across all 49 Markdown files found that, and the fence regression came from its own probes, not from the criteria. A count that matches is weak evidence of "unchanged". Separately, the Planner reading the Makefile before planning removed a third of the backlog item and saved a task. No change to a protected file is proposed.

## Waiting for you

- Choose between fixing the practice app's weak rollback test or keeping it for exercise 03: see the proposal "Fix the practice app's weak rollback test, or keep it for exercise 03?" in [the backlog](../documentation/backlog.md).
- Decide whether to schedule the callout follow-ups ("Callouts: split joined callouts, and skip quoted fences").
- Approve or reject the merge of `session/2026-12-22-glossary-link-and-callouts`.
