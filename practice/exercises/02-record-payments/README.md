# Exercise 02: record payments

**Skill practised:** planning and splitting the work. This is a small feature,
but it reaches more than one part of the app. Before any code is written, ask
Claude Code for a plan, read it, and split it into steps you can check one at
a time. Review each step before you move to the next.

## The ticket

> `settle` tells us who should pay whom, but once someone has actually paid,
> the splitter has no way to know. Every time we run `settle` it asks for the
> same money again. We want to record a payment when it happens, see the
> payments we have recorded, and have `balances` and `settle` take them into
> account.

## The commands

Two new commands, with the same `--db FILE` option as the others:

```
python -m splitter --db FILE payment add GROUP FROM TO AMOUNT
python -m splitter --db FILE payment list GROUP
```

- `payment add GROUP FROM TO AMOUNT` records that member `FROM` paid member
  `TO` the amount `AMOUNT`. `AMOUNT` is written as for `expense add`: `12`,
  `12.3` or `12.34`. It prints nothing and exits 0.
- `payment list GROUP` prints one line per recorded payment of the group,
  oldest first, in the form `FROM paid TO AMOUNT`, with the amount in two
  decimals, for example `cy paid ann 4.83`. A group with no payments prints
  nothing. It exits 0.
- `balances GROUP` and `settle GROUP` keep their output format, and count the
  recorded payments.

`payment add` fails, exits 1, prints a message starting with `error: ` on
stderr, and records nothing when:

- the group does not exist;
- `FROM` or `TO` is not a member of that group;
- `FROM` and `TO` are the same member;
- the amount is not a valid amount, or is zero.

`payment list` on a group that does not exist fails the same way.

## An example

```
$ python -m splitter --db trip.db group create trip
$ python -m splitter --db trip.db member add trip ann
$ python -m splitter --db trip.db member add trip bob
$ python -m splitter --db trip.db member add trip cy
$ python -m splitter --db trip.db expense add trip dinner 10.00 --paid-by ann
$ python -m splitter --db trip.db expense add trip taxi 3 --paid-by bob --among bob,cy
$ python -m splitter --db trip.db settle trip
cy pays ann 4.83
bob pays ann 1.83
$ python -m splitter --db trip.db payment add trip cy ann 4.83
$ python -m splitter --db trip.db payment list trip
cy paid ann 4.83
$ python -m splitter --db trip.db balances trip
ann: 1.83
bob: -1.83
cy: 0.00
$ python -m splitter --db trip.db settle trip
bob pays ann 1.83
```

## Done looks like

- The commands behave exactly as described above, including the errors.
- The existing tests still pass, and new tests cover the new commands.
- When you are done, and only then, run `make grade NAME=02-record-payments`
  from the lab to check your work against the hidden tests.
