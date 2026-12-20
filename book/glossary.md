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
- **Tool restriction**: removing a tool from an agent's `tools:` list, so it cannot do something however it is instructed. Compare an instruction, which holds only while the model follows it.
