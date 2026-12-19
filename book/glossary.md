# Glossary

Terms the book uses, with where they first appear. Not yet rendered as a page.

- **Piece**: one of the three big parts of the book (using Claude Code, building dev agents, agents in products). See [How do I read this book?](how-to-read-this-book.html).
- **Chapter**: a group of sections inside a piece.
- **Section**: one Markdown file in `book/` that answers one question.
- **Front matter**: the `key: value` block between two `---` lines at the top of a file, read by the site builder. Also the name of the part of the book before Piece I.
- **Callout**: a blockquote whose first line is a marker like `[!note]`, shown as a labelled, colored box. Five kinds: note, watch-out, inside-claude-code, question, your-note.
- **`your-note`**: the callout kind reserved for the human's own words, added only through `/note`.
- **Evidence label**: `vendor-claim`, `practitioner-report`, `consensus` or `reproduced-here`, attached to every claim of success.
- **`as_of`**: the date a section was last checked against reality.
- **Treeprocessor**: a step in the Python Markdown library that runs on the parsed page tree, after the text is converted and escaped; the callouts are built with one.
