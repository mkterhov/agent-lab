"""Hidden tests for exercise 01: what `balances` prints for someone who owes.

They go through the command line only, so any fix that makes the output right
passes, wherever it is made.
"""

import pytest
from splitter.cli import main


def run(db, *args):
    return main(["--db", str(db), *args])


def lines(capsys, db, *args):
    capsys.readouterr()
    assert run(db, *args) == 0
    return capsys.readouterr().out.splitlines()


@pytest.fixture
def trip(tmp_path):
    db = tmp_path / "splitter.db"
    assert run(db, "group", "create", "trip") == 0
    for name in ["ann", "bob", "cy"]:
        assert run(db, "member", "add", "trip", name) == 0
    return db


def test_small_debts_show_as_owing(trip, capsys):
    assert run(trip, "expense", "add", "trip", "coffee", "1.50", "--paid-by", "ann") == 0
    assert lines(capsys, trip, "balances", "trip") == ["ann: 1.00", "bob: -0.50", "cy: -0.50"]
    assert lines(capsys, trip, "settle", "trip") == ["cy pays ann 0.50", "bob pays ann 0.50"]


@pytest.mark.parametrize(
    ("amount", "owes"),
    [("0.03", "-0.01"), ("2.97", "-0.99"), ("3.00", "-1.00"), ("3.03", "-1.01")],
)
def test_debts_around_one_unit_show_as_owing(trip, capsys, amount, owes):
    assert run(trip, "expense", "add", "trip", "snack", amount, "--paid-by", "ann") == 0
    balances = dict(line.split(": ") for line in lines(capsys, trip, "balances", "trip"))
    assert balances["bob"] == owes
    assert balances["cy"] == owes


def test_a_settled_member_shows_zero(trip, capsys):
    taxi = ["taxi", "1.00", "--paid-by", "bob", "--among", "bob"]
    assert run(trip, "expense", "add", "trip", *taxi) == 0
    assert lines(capsys, trip, "balances", "trip") == ["ann: 0.00", "bob: 0.00", "cy: 0.00"]
