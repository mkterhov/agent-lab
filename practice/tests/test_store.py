import sqlite3

import pytest

from splitter.ledger import Expense
from splitter.store import Store


@pytest.fixture
def store(tmp_path):
    with Store.open(tmp_path / "splitter.db") as s:
        yield s


def test_group_members_and_expenses_round_trip(tmp_path):
    path = tmp_path / "splitter.db"
    with Store.open(path) as store:
        store.create_group("trip")
        for name in ["ann", "bob", "cy"]:
            store.add_member("trip", name)
        store.add_expense("trip", Expense.split_evenly("dinner", 1000, "ann", ["ann", "bob", "cy"]))

    with Store.open(path) as store:
        assert store.members("trip") == ["ann", "bob", "cy"]
        [expense] = store.expenses("trip")
        assert expense.description == "dinner"
        assert expense.amount_cents == 1000
        assert expense.paid_by == "ann"
        assert expense.shares == {"ann": 334, "bob": 333, "cy": 333}


def test_duplicate_group_or_member_is_rejected(store):
    store.create_group("trip")
    store.add_member("trip", "ann")
    with pytest.raises(sqlite3.IntegrityError):
        store.create_group("trip")
    with pytest.raises(sqlite3.IntegrityError):
        store.add_member("trip", "ann")


def test_unknown_group_raises_key_error(store):
    with pytest.raises(KeyError):
        store.members("nope")


def test_expense_for_a_non_member_is_rejected_and_nothing_is_saved(store):
    store.create_group("trip")
    store.add_member("trip", "ann")
    with pytest.raises(KeyError):
        store.add_expense("trip", Expense.split_evenly("taxi", 500, "ann", ["ann", "zed"]))
    assert store.expenses("trip") == []
