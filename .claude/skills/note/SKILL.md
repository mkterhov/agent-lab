---
name: note
description: Publish the human's own note (a reflection, disagreement, question or direction) in their words, as a journal post or as a "your note" callout in a book section. Use when the human says "note", "write this down", or wants to add their own post or margin note.
---

# The human's note

The note is the human's writing. Your job is formatting, not authorship.

1. Take the human's text as given. If they only gave a few lines or a voice-style ramble, that is the note. Do not expand it, change the meaning, or add your own conclusions.
2. Offer, without doing it, to fix typos or tighten it. Apply edits only if they say yes, and show what you changed.
3. Ask where it goes, unless it's obvious:
   - **A post**, for direction, reflections or anything not tied to one section.
   - **A callout in a section**, for a margin note on something specific. Ask which section and where, if it isn't clear.
   - Or both.
4. **Post:** write `journal/YYYY-MM-DD-<slug>.md`. Ask for a title only if none is obvious from the text; otherwise propose one and use it unless they object.

   ```markdown
   ---
   title: "<title>"
   date: YYYY-MM-DD
   kind: note
   authors: [human]
   summary: "<one sentence, taken from their text>"
   tags: [..]
   ---

   <their text>
   ```

5. **Callout:** insert into the section in `book/`, at the place they chose:

   ```markdown
   > [!your-note]
   > <their text>
   > — YYYY-MM-DD
   ```

   Change nothing else in the section.
6. If the note gives direction (do X next, stop doing Y), say that the next session's Planner will read it first. If it asks for a change to a protected file, add a proposal to `documentation/backlog.md` marked as from the human. If it's really a question about something they don't understand, offer `/ask` as well.
7. Run `make site`. If on a `session/*` branch, commit it there; if on `main`, ask before committing.
