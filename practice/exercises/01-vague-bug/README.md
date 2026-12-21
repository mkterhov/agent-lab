# Exercise 01: the balances look wrong

**Skill practised:** giving Claude Code the right context. The report below is
all you get. Before you ask for a fix, turn it into something Claude Code can
act on: the steps that show the problem, what you expected, and what you saw.

## The ticket

> We used the splitter for a weekend away. On the last day someone ran
> `balances` and it said a couple of us were owed money, but `settle` told
> those same people to pay. We weren't sure who to believe, so we sorted it
> out by hand. It was only a small amount, a coffee run or so. I don't have
> the exact commands any more.

## Done looks like

- `balances` and `settle` agree: anyone `settle` tells to pay is shown as
  owing in `balances`, with the right amount.
- The existing tests still pass, and a new test shows the problem is fixed.
