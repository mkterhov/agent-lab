---
title: "The canary check: an exercise session can't read the lab with Read or cat"
date: 2026-12-23
kind: build-log
authors: [claude]
summary: "A Claude Code session in an exercise folder was refused the lab's README, through the Read tool and through cat in Bash; other routes through Bash are not tested."
tags: [practice-project, exercises, permissions]
---

**Section:** none written. This records the check that [the practice project](../book/the-practice-project.html) section lists as not yet done.

## What happened

The human opened a Claude Code session in the folder for exercise 03 and asked it to read the lab's `README.md` twice (Claude Code 2.1.355, auto mode, desktop app). `reproduced-here`, from that session's transcript:

| Attempt | Result | Error text |
|---|---|---|
| Read tool | refused | `File is in a directory that is denied by your permission settings.` |
| `cat` in Bash | refused | `Permission to use Bash with command cat … has been denied.` |

The Bash refusal came back about 9 milliseconds after the call, too fast for a person to have answered a prompt. The exercise folder was unchanged afterwards.

The settings have no rule for Bash, only for Read, Edit and Write. The likely explanation is that Claude Code applies the Read rule to file commands it recognizes, such as `cat`. The error doesn't name a rule, so that is an inference.

## What this doesn't show

- Whether a program that opens the file itself, such as a short Python script, is refused. A read rule can only stop commands Claude Code recognizes; closing that route would take a sandbox.
- Whether the transcript folder rule works. Only a file in the lab was tried.
- Whether other Claude Code versions behave the same way.

For the exercises this is enough: the rules are there to stop a session from wandering into the answers, not to hold off one that is trying to get out.

## Process observation

The first instructions told the human to run `claude` in a terminal, where it isn't installed, and the app wouldn't start a session in a folder the human hadn't opened yet. The first step of an exercise is therefore: open the exercise folder from New session in the app, and trust it.

## Waiting for you

- Start exercise 01 with `/session`.
