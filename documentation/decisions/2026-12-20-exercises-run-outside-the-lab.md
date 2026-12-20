# Exercises run outside the lab, and a script does the grading

- **Date:** 2026-12-20
- **Status:** accepted (2026-12-20). The human chose this design in session 3 of 2026-12-20 (branch `day/2026-12-20-3`) after reading the Scout's research. The protected changes it needs (the exercise folder's settings template, and answer keys written unread) still need the human's approval when they are built.
- **Source:** the session conversation. The human's question was whether answer keys could be limited to the agent that needs them, "an exercise of limiting agent access to areas where they should not have access", without letting "the approach of making a test fair influence our main setup design too much".

## Context

`make exercise` restores an exercise's starting state into `practice/`, inside the lab repo. A Claude Code session doing the exercise there can reach the answer in several ways:

- `../evals/datasets/practice/`, where answer keys live;
- the git history: the start commit, and a plain `git diff` against `HEAD`, both show the planted change;
- the `AGENTS.md` and `CLAUDE.md` files above `practice/`, which Claude Code loads into the session.

Three designs were weighed: (A) no agent reads the key and a script grades; (B) a `PreToolUse` hook lets only the Evaluator read the key; (C) exercises, their starting state and history live outside the lab checkout.

## What the sources say (read 2026-12-20)

- Settings deny rules apply to the whole session, subagents included, so they can't let one subagent through; `Read(path)` rules are best-effort for the file tools and don't cover Bash. A `PreToolUse` hook's input carries `agent_type`, so per-subagent rules are possible with a hook. Sources: [permissions](https://code.claude.com/docs/en/permissions), [subagents](https://code.claude.com/docs/en/sub-agents), [hooks](https://code.claude.com/docs/en/hooks). `vendor-claim`
- Claude Academy teaches least privilege for subagents ("Designing effective subagents") and hooks as gates, with sandboxing for what permissions can't cover ("Hooks as approval gates"). It says nothing specific about hiding answer keys from the agent under test. `vendor-claim`
- OWASP [LLM06:2025 Excessive Agency](https://genai.owasp.org/llmrisk/llm062025-excessive-agency/): minimize each agent's tools and permissions, and enforce authorization outside the model. `consensus`
- Agents under evaluation have found answers in their environment, often in git history ([NIST CAISI examples](https://www.nist.gov/caissi/2-examples-cheating-caisis-agent-evaluations)). `practitioner-report`

## Decision

C as the base, with a grading script from A. B is dropped.

1. **Each exercise runs in its own folder outside the lab checkout** (for example `~/agent-lab-practice/<nn-slug>/`), created by `make exercise`. Its git repository is new, and its first commit is the starting state, so neither history nor `git diff` shows the planted change. No lab instruction files sit above it.
2. **That folder gets a settings file with session-wide deny rules** for the lab's paths. Session-wide rules are enough here, because the whole session is the one being graded.
3. **Grading is a script** (`make grade NAME=<nn-slug>`). It copies the finished folder somewhere temporary, adds the hidden tests from `evals/datasets/practice/<nn-slug>/`, runs them, and prints the full results: which tests failed, the errors, and the diff. The Evaluator runs it and judges from that output. The Evaluator is a lab agent and may also read the key; no per-agent hook is needed.
4. **The lab's own agents, settings and hooks don't change** for this. Fairness lives in the exercise folder and the grading script.
5. **Public text never names a planted bug.** The book and the session logs are published, and a later agent under test could find them on the web.

## Why

- B existed only because the graded session and the grader shared the lab repo. Separating them removes the need for it, and with it a per-agent hook in the lab's main setup.
- C is the only option that closes the git-history leak.
- The grading script doubles as the eval runner when the dev agents are tested on the same exercises (Piece II), so it isn't built for fairness alone.

## Costs and open points

- `make` runs in Docker, so the container needs the outside folder mounted (a Compose change and a folder on the host).
- Unverified: whether a Claude Code session in the exercise folder can still reach the lab by absolute path despite the deny rules. Check it with a harmless decoy file, as proposed in the backlog.
- This replaces the backlog proposal that `practice/.claude/settings.json` deny answer-key reads, and the earlier plan to restore exercises into `practice/`.
