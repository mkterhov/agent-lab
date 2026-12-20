---
name: brief
description: Produce only an Agent Lab briefing post for the current roadmap stage (no build tasks) by running the Scout subagent, outside the stage's update pass. Use when the human asks for "brief", "what's new", or the news on the current stage without a full /day.
---

# Briefing only

The lab normally reads the news only at a stage's update pass (see `/day`). This skill is for when the human wants a look sooner. Its items are parked: the Planner does not act on them mid-stage unless one breaks something already built.

1. Window: from the date of the newest briefing in `journal/` (or the current stage's start) to today. If `journal/<today>-briefing.md` exists, ask whether to extend it or stop.
2. If on `main`, create `day/<today>` first (`git switch -c day/<today>`), so the post goes through the same approval as everything else.
3. Run the `scout` subagent with the window and the current stage.
4. Run `make site` and `make check`.
5. Show the human the "In short" and "Updates for what Stage N built" sections and the post path. Say plainly which items, if any, break something already built. Offer `/day` to carry on, or a merge of just the briefing (only on an explicit yes, with `git merge --no-ff`).
