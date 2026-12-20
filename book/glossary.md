# Glossary

Terms the book uses, with where they first appear.

- **Piece**: one of the three big parts of the book (using Claude Code, building dev agents, agents in products). See [How do I read this book?](how-to-read-this-book.html).
- **Chapter**: a group of sections inside a piece.
- **Section**: one Markdown file in `book/` that answers one question.
- **Front matter**: the `key: value` block between two `---` lines at the top of a file, read by the site builder. Also the name of the part of the book before Piece I.
- **Callout**: a blockquote whose first line is a marker like `[!note]`, shown as a labelled, colored box. Five kinds: note, watch-out, inside-claude-code, question, your-note.
- **`your-note`**: the callout kind reserved for the human's own words, added only through `/note`.
- **Evidence label**: `vendor-claim`, `practitioner-report`, `consensus` or `reproduced-here`, attached to every claim of success.
- **`as_of`**: the date a section was last checked against reality.
- **Treeprocessor**: a step in the Python Markdown library that runs on the parsed page tree, after the text is converted and escaped; the callouts are built with one.
- **Orchestrator**: the main Claude Code session, the one you talk to. It runs each role as a subagent in turn and passes only distilled results between them. See [How a session works](how-a-session-works.html).
- **Subagent**: a separate Claude Code instance with its own instructions and tool list, defined in one file under `.claude/agents/`.
- **Scout**: the role that reads the web at an update pass and writes the briefing. The only role with web tools.
- **Planner**: the role that picks a session's section and at most three tasks, with acceptance criteria.
- **Builder**: the role that implements one task: code, tests, exercises.
- **Evaluator**: the role that runs the checks and judges a diff against the task's criteria (accept, revise or reject).
- **Reporter**: the role that writes the book section and the session log.
- **Build session**: a session in which agents build the tasks the section needs.
- **Exercise session**: a session in which the human does a planted exercise with Claude Code and the Reporter turns what happened into the section.
- **Update pass**: the session at the end of a stage in which the Scout reads what changed on the stage's topics and the tasks update what the stage built.
- **Protected file**: a file agents may not change without the human's approval (for example `AGENTS.md` and `.claude/agents/**`). The full list is in [How a session works](how-a-session-works.html).
- **Proposal**: an agent's written request to change a protected file, with what, why and evidence, in `documentation/backlog.md`. The human decides.
- **Prompt injection**: text inside content a model reads (a web page, a code comment) that tries to give the model orders. The reason the web reader and the code editor are separate roles.
- **Practice project**: `practice/`, a small realistic app (an expense splitter) that exercises are planted in. Not one of the human's real projects. See [The practice project](the-practice-project.html).
- **Exercise**: a task on the practice project, in `practice/exercises/<nn-slug>/`, with a brief and a `start` file.
- **Brief**: an exercise's `README.md`: what to do and what done looks like. Readable by the session doing the exercise.
- **Answer key**: what an exercise's planted problem is and how to grade a fix; kept under `evals/datasets/practice/`, out of the session's reach, and protected.
- **Starting state**: the `practice/` tree in the commit named by an exercise's `start` file; `make exercise NAME=<nn-slug>` restores it.
- **Invariant**: a fact that must always be true and can be checked exactly, such as "the parts of a split add up to the whole" or "balances sum to zero".
- **Largest remainder method**: a way to split an amount in whole cents: round each part down, then give the lost cents one each to the parts that lost the most.
- **Settle-up plan**: a short list of payments that brings every member's balance to zero. Here a greedy plan, not always the shortest.
- **Rootdir**: the folder pytest treats as the project's top; a `pytest.ini` in `practice/` makes it the rootdir so the lab's settings do not apply.
- **Walled off**: kept apart in both directions so neither side depends on the other; here, `practice/` and the lab's code, tests and linter.
- **Shallow clone**: a git clone with only recent history; it may lack the commit an exercise starts from.
- **Mutation testing** (by hand here): change the code a little on purpose and check that a test fails. A change no test notices is a survivor and shows a weak test.
- **Audit hook**: a Python hook (`sys.addaudithook`) that sees events such as file opens; used in a test to prove the code never touches `evals/`.
- **Tool restriction**: removing a tool from an agent's `tools:` list, so it cannot do something however it is instructed. Compare an instruction, which holds only while the model follows it.
