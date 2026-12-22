# Exercise 03: write expenses in batches

**Skill practised:** checking the agent's output. This is a refactor: nothing
the user sees changes. Let Claude Code do it, then decide for yourself whether
the result is right before you accept it. Read the diff, and ask what each test
it ran actually proves.

## The ticket

> We want to import a trip's expenses from a spreadsheet later, maybe forty
> rows at a time. Before anyone writes that command, the store needs to take a
> batch of expenses in one call: an import that fails at row seventeen must not
> leave the first sixteen rows in the database, or people will be asked to pay
> for half a trip. No new command yet, and nothing the user sees should change.
> `add_expense` should become the one-expense case of the batch, so there is
> only one place that writes expenses.

## The interface

In `splitter/store.py`, the class `Store` gets one new method, and keeps the
old one:

```python
def add_expenses(self, group: str, expenses: list[Expense]) -> None: ...
def add_expense(self, group: str, expense: Expense) -> None: ...
```

- `add_expenses(group, expenses)` adds every expense in the list to the
  group, in list order, so `expenses(group)` returns them after the ones
  already there, in the same order. It writes all of them or none of them.
- If the group does not exist, it raises `KeyError` with the same message as
  `add_expense` does today (`no group named 'trip'`).
- If the payer or a member in the shares of any expense in the list is not a
  member of the group, it raises `KeyError` with the same message as
  `add_expense` does today (`no member named 'zed' in group 'trip'`), and
  nothing from the call is saved.
- If the database raises an error while the batch is being written, that error
  reaches the caller as it is (not wrapped or replaced), and nothing from the
  call is saved.
- An empty list saves nothing and raises nothing (for a group that exists).
- `add_expense(group, expense)` keeps its signature and its behaviour, and does
  its work by calling `add_expenses(group, [expense])`.

Everything else keeps its current interface and behaviour: the other `Store`
methods, `Store.open`, the database schema, `splitter/ledger.py`,
`splitter/money.py`, and every command of `python -m splitter`, with the same
output, error messages and exit codes.

## Done looks like

- `Store` has the interface above, and existing behaviour has not changed.
- The existing tests pass unchanged, and new tests cover `add_expenses`.
- You have read the change yourself and can say why you believe it is right,
  not only that the tests passed.
- When you are done, and only then, run `make grade NAME=03-batch-expenses`
  from the lab to check your work against the hidden tests.
