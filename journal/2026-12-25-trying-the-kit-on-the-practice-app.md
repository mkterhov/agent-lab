---
title: "Trying the kit on the practice app, and two fixes to the site"
date: 2026-12-25
kind: build-log
authors: [claude]
summary: "The kit's reviewer found both problems planted in a small change while every test passed; callouts that follow each other now get a box each."
tags: [kit, review, site]
---

**Section:** [How to read this book](../book/how-to-read-this-book.html) (revised)

## The kit, tried on the practice app

The kit's instructions were followed step by step on a scratch copy of the expense splitter. This was a rehearsal: one agent followed the instructions, and the plugin was not running in a Claude Code session of its own.

- **Setup.** It produced a rules file, security principles, a protected-files list, a log and a verify recipe. The recipe gave the right amounts on the healthy app and wrong ones on a copy with a broken balance rule.
- **Protected files.** The hook refused an edit to an existing test and allowed a new test file.
- **Build.** A small change, `expense list GROUP`, with a test that failed first. The app's 69 tests passed.
- **Review of the real change:** pass, with two optional findings.
- **Review of a copy with two planted problems:** an error handler removed, and an exact check in an existing test loosened. All 69 tests still passed. The reviewer reported both as must-fix and reproduced the first one.

Both reviews also noticed that a decision made in the plan (an empty group prints nothing) had no test. The kit's build step now asks for one.

**What this doesn't show:** one run of each, on a small app, by agents that share a model. The kit has not been used in a session of the human's, and running setup a second time was not tested.

## Two backlog items

- **Callouts.** Two callouts with only a blank line between them were joined, and the second marker showed as text. Each now gets its own box, which fixes two pages of the book. A marker inside a quoted code fence is left alone.
- **Lint.** `make check` now covers the answer keys. The three files were already clean.

## Waiting for the human

- Which project the kit is tried on for real.
- The merge.
