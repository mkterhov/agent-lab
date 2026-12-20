---
name: ask
description: Record a question the human doesn't understand yet ("why have evals?", "what is a hook really doing?") so the next session answers it in the book. Use when the human says "ask", "I don't get X", or "why do we ...".
---

# The human's question

The question is the human's text. Your job is to record it, not to answer it here at length.

1. Take the question as given. Don't rephrase it. If it's unclear what part of the book it's about, ask one short question; otherwise guess the section from `book/outline.md` (or "none yet").
2. Append to `documentation/questions.md` (create it with a `# Questions` heading if missing):

   ```markdown
   ### YYYY-MM-DD: <their question, verbatim>
   - **Section:** <the section it belongs to, or "none yet">
   - **Status:** open
   ```

3. If a short answer would unblock them right now, give it in a few lines, and say the full answer will go into the book in the next session. The record stays open until a section answers it.
4. Say that the next `/session` session's Planner picks open questions first.
5. If on a `session/*` branch, commit it there (`git commit -m "Question: <short form>"`); if on `main`, ask before committing.
