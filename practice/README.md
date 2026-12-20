# Expense splitter

A small app for splitting shared expenses in a group: who paid, who owes, and
the payments that settle everyone up. It is the lab's practice project: the
exercises in the book start from this code.

## Layout

| File | What it does |
|---|---|
| `splitter/money.py` | integer cents: even and weighted splits that add up exactly, parsing and formatting amounts |
| `splitter/ledger.py` | `Expense`, balances per member, the settle-up plan |
| `splitter/store.py` | SQLite storage for groups, members, expenses and their shares |
| `splitter/cli.py` | the command line |
| `tests/` | pytest suite |

All money is integer cents. A split hands its leftover cents one each to the
first members, so `10.00` among three is `3.34, 3.33, 3.33`.

## Use

```bash
python -m splitter --db trip.db group create trip
python -m splitter --db trip.db member add trip ann
python -m splitter --db trip.db member add trip bob
python -m splitter --db trip.db expense add trip dinner 25.00 --paid-by ann
python -m splitter --db trip.db balances trip
python -m splitter --db trip.db settle trip
```

## Tests

From the repository root: `make practice-test` (in the container). From this
folder: `pytest`. Standard library only; pytest is the one test dependency.
