"""Hidden tests for exercise 03: `Store.add_expenses`, and nothing else changed.

The database failures are made with SQLite triggers added to the file from a
second connection, so they need nothing from the implementation beyond the
brief's interface and its unchanged schema.
"""

import sqlite3

import pytest
from splitter.cli import main
from splitter.ledger import Expense
from splitter.store import Store

MEMBERS = ["ann", "bob", "cy"]


def make_group(path):
    with Store.open(path) as store:
        store.create_group("trip")
        for name in MEMBERS:
            store.add_member("trip", name)


def add_trigger(path, sql):
    conn = sqlite3.connect(path)
    try:
        conn.execute(sql)
        conn.commit()
    finally:
        conn.close()


FAIL_ON_EXPENSE = (
    "CREATE TRIGGER boom BEFORE INSERT ON expenses WHEN NEW.description = 'boom'"
    " BEGIN SELECT RAISE(ABORT, 'boom'); END"
)
FAIL_ON_SHARES = (
    "CREATE TRIGGER boom BEFORE INSERT ON shares"
    " WHEN (SELECT description FROM expenses WHERE id = NEW.expense_id) = 'boom'"
    " BEGIN SELECT RAISE(ABORT, 'boom'); END"
)


def even(description, cents, paid_by, among=MEMBERS):
    return Expense.split_evenly(description, cents, paid_by, list(among))


@pytest.fixture
def path(tmp_path):
    db = tmp_path / "splitter.db"
    make_group(db)
    return db


def saved(path):
    with Store.open(path) as store:
        return store.expenses("trip")


def test_add_expenses_saves_the_batch_after_existing_expenses_in_order(path):
    first = even("first", 900, "ann")
    batch = [even("second", 1000, "bob"), even("third", 7, "cy", ["ann", "cy"])]
    with Store.open(path) as store:
        store.add_expense("trip", first)
        store.add_expenses("trip", batch)
    assert saved(path) == [first, *batch]


def test_add_expenses_keeps_uneven_and_weighted_shares_exactly(path):
    batch = [
        even("dinner", 1000, "ann"),
        Expense.split_by_weights("rent", 100001, "cy", {"ann": 2, "bob": 1, "cy": 3}),
    ]
    with Store.open(path) as store:
        store.add_expenses("trip", batch)
    assert [e.shares for e in saved(path)] == [e.shares for e in batch]


def test_add_expenses_with_an_empty_list_saves_nothing(path):
    with Store.open(path) as store:
        assert store.add_expenses("trip", []) is None
    assert saved(path) == []


def test_add_expenses_to_an_unknown_group_raises_key_error(path):
    with Store.open(path) as store, pytest.raises(KeyError) as error:
        store.add_expenses("nope", [even("dinner", 900, "ann")])
    assert error.value.args[0] == "no group named 'nope'"


@pytest.mark.parametrize(
    "bad",
    [
        Expense.split_evenly("taxi", 500, "ann", ["ann", "zed"]),
        Expense.split_evenly("taxi", 500, "zed", ["ann", "bob"]),
    ],
    ids=["share", "payer"],
)
def test_a_non_member_anywhere_in_the_batch_saves_nothing(path, bad):
    before = even("before", 300, "ann")
    with Store.open(path) as store:
        store.add_expense("trip", before)
        with pytest.raises(KeyError) as error:
            store.add_expenses("trip", [even("ok", 900, "bob"), bad, even("ok2", 10, "cy")])
    assert error.value.args[0] == "no member named 'zed' in group 'trip'"
    assert saved(path) == [before]


@pytest.mark.parametrize("trigger", [FAIL_ON_EXPENSE, FAIL_ON_SHARES], ids=["expense", "shares"])
def test_a_database_error_part_way_through_the_batch_saves_nothing(path, trigger):
    before = even("before", 300, "ann")
    with Store.open(path) as store:
        store.add_expense("trip", before)
    add_trigger(path, trigger)
    batch = [even("ok", 900, "bob"), even("ok2", 600, "cy"), even("boom", 30, "ann")]
    with Store.open(path) as store:
        with pytest.raises(sqlite3.IntegrityError, match="boom"):
            store.add_expenses("trip", batch)
        assert store.expenses("trip") == [before]
    assert saved(path) == [before]


def test_the_store_still_works_after_a_failed_batch(path):
    add_trigger(path, FAIL_ON_EXPENSE)
    good = even("good", 900, "ann")
    with Store.open(path) as store:
        with pytest.raises(sqlite3.IntegrityError):
            store.add_expenses("trip", [good, even("boom", 30, "ann")])
        store.add_expenses("trip", [good])
        assert store.expenses("trip") == [good]


def test_add_expense_calls_add_expenses_with_a_one_item_list(path, monkeypatch):
    calls = []

    def spy(self, group, expenses):
        calls.append((group, list(expenses)))

    monkeypatch.setattr(Store, "add_expenses", spy)
    expense = even("dinner", 900, "ann")
    with Store.open(path) as store:
        assert store.add_expense("trip", expense) is None
    assert calls == [("trip", [expense])]


def test_add_expense_still_saves_one_expense(path):
    expense = even("dinner", 1000, "ann")
    with Store.open(path) as store:
        store.add_expense("trip", expense)
    [back] = saved(path)
    assert back == expense
    assert back.shares == {"ann": 334, "bob": 333, "cy": 333}


def test_add_expense_still_rejects_a_non_member_and_saves_nothing(path):
    with Store.open(path) as store, pytest.raises(KeyError) as error:
        store.add_expense("trip", Expense.split_evenly("taxi", 500, "ann", ["ann", "zed"]))
    assert error.value.args[0] == "no member named 'zed' in group 'trip'"
    assert saved(path) == []


def test_add_expense_still_saves_nothing_when_its_shares_fail(path):
    add_trigger(path, FAIL_ON_SHARES)
    with Store.open(path) as store, pytest.raises(sqlite3.IntegrityError, match="boom"):
        store.add_expense("trip", even("boom", 900, "ann"))
    assert saved(path) == []


def run(db, *args):
    return main(["--db", str(db), *args])


def test_cli_output_is_unchanged(tmp_path, capsys):
    db = tmp_path / "splitter.db"
    assert run(db, "group", "create", "trip") == 0
    for name in MEMBERS:
        assert run(db, "member", "add", "trip", name) == 0
    assert run(db, "expense", "add", "trip", "dinner", "10.00", "--paid-by", "ann") == 0
    assert (
        run(db, "expense", "add", "trip", "taxi", "3", "--paid-by", "bob", "--among", "bob,cy") == 0
    )
    assert capsys.readouterr().out == ""
    assert run(db, "balances", "trip") == 0
    assert capsys.readouterr().out.splitlines() == ["ann: 6.66", "bob: -1.83", "cy: -4.83"]
    assert run(db, "settle", "trip") == 0
    assert capsys.readouterr().out.splitlines() == ["cy pays ann 4.83", "bob pays ann 1.83"]


def test_cli_errors_are_unchanged(tmp_path, capsys):
    db = tmp_path / "splitter.db"
    make_group(db)
    taxi = ["expense", "add", "trip", "taxi", "5", "--paid-by", "ann", "--among", "ann,zed"]
    assert run(db, *taxi) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == "error: no member named 'zed' in group 'trip'\n"
    assert run(db, "expense", "add", "nope", "x", "1", "--paid-by", "ann") == 1
    assert capsys.readouterr().err == "error: no group named 'nope'\n"
    assert saved(db) == []
