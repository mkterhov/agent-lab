"""Hidden tests for exercise 02 (record payments).

They go only through the command line the brief specifies: `payment add`,
`payment list`, `balances` and `settle`, called as `splitter.cli.main(argv)`.
"""

import pytest
from splitter.cli import main


def run(capsys, db, *args):
    """Run one command; return (exit code, stdout lines, stderr)."""
    code = main(["--db", str(db), *args])
    out, err = capsys.readouterr()
    return code, out.splitlines(), err


@pytest.fixture
def trip(tmp_path, capsys):
    """The brief's example group: ann is owed 6.66, bob owes 1.83, cy owes 4.83."""
    db = tmp_path / "trip.db"
    setup = [
        ["group", "create", "trip"],
        ["member", "add", "trip", "ann"],
        ["member", "add", "trip", "bob"],
        ["member", "add", "trip", "cy"],
        ["expense", "add", "trip", "dinner", "10.00", "--paid-by", "ann"],
        ["expense", "add", "trip", "taxi", "3", "--paid-by", "bob", "--among", "bob,cy"],
    ]
    for args in setup:
        assert run(capsys, db, *args)[0] == 0
    return db


def test_a_group_without_payments_lists_nothing(trip, capsys):
    assert run(capsys, trip, "payment", "list", "trip") == (0, [], "")


def test_payments_are_listed_oldest_first_in_two_decimals(trip, capsys):
    assert run(capsys, trip, "payment", "add", "trip", "cy", "ann", "4.83") == (0, [], "")
    assert run(capsys, trip, "payment", "add", "trip", "bob", "ann", "1") == (0, [], "")
    assert run(capsys, trip, "payment", "add", "trip", "bob", "cy", "0.5") == (0, [], "")
    assert run(capsys, trip, "payment", "list", "trip") == (
        0,
        ["cy paid ann 4.83", "bob paid ann 1.00", "bob paid cy 0.50"],
        "",
    )


def test_the_briefs_example(trip, capsys):
    assert run(capsys, trip, "payment", "add", "trip", "cy", "ann", "4.83")[0] == 0
    assert run(capsys, trip, "balances", "trip")[:2] == (0, ["ann: 1.83", "bob: -1.83", "cy: 0.00"])
    assert run(capsys, trip, "settle", "trip")[:2] == (0, ["bob pays ann 1.83"])


def test_paying_what_settle_says_settles_the_group(trip, capsys):
    for line in run(capsys, trip, "settle", "trip")[1]:
        payer, _, payee, amount = line.split()
        assert run(capsys, trip, "payment", "add", "trip", payer, payee, amount)[0] == 0
    assert run(capsys, trip, "balances", "trip")[1] == ["ann: 0.00", "bob: 0.00", "cy: 0.00"]
    assert run(capsys, trip, "settle", "trip")[:2] == (0, [])


def test_paying_too_much_turns_the_debt_around(trip, capsys):
    assert run(capsys, trip, "payment", "add", "trip", "bob", "ann", "3")[0] == 0
    assert run(capsys, trip, "balances", "trip")[1] == ["ann: 3.66", "bob: 1.17", "cy: -4.83"]
    assert run(capsys, trip, "settle", "trip")[1] == ["cy pays ann 3.66", "cy pays bob 1.17"]


def test_a_payment_between_members_who_owe_nothing_to_each_other(trip, capsys):
    assert run(capsys, trip, "payment", "add", "trip", "ann", "cy", "2.00")[0] == 0
    assert run(capsys, trip, "balances", "trip")[1] == ["ann: 8.66", "bob: -1.83", "cy: -6.83"]


@pytest.mark.parametrize(
    "args",
    [
        ["nope", "cy", "ann", "1.00"],
        ["trip", "dee", "ann", "1.00"],
        ["trip", "cy", "dee", "1.00"],
        ["trip", "cy", "cy", "1.00"],
        ["trip", "cy", "ann", "0"],
        ["trip", "cy", "ann", "0.00"],
        ["trip", "cy", "ann", "abc"],
        ["trip", "cy", "ann", "1.234"],
    ],
    ids=[
        "unknown-group",
        "unknown-from",
        "unknown-to",
        "same-member",
        "zero",
        "zero-cents",
        "not-a-number",
        "three-decimals",
    ],
)
def test_a_bad_payment_fails_and_records_nothing(trip, capsys, args):
    code, out, err = run(capsys, trip, "payment", "add", *args)
    assert code == 1
    assert out == []
    assert err.startswith("error: ")
    assert run(capsys, trip, "payment", "list", "trip") == (0, [], "")
    assert run(capsys, trip, "balances", "trip")[1] == ["ann: 6.66", "bob: -1.83", "cy: -4.83"]


def test_a_member_of_another_group_cant_pay_in_this_one(trip, capsys):
    assert run(capsys, trip, "group", "create", "home")[0] == 0
    assert run(capsys, trip, "member", "add", "home", "dee")[0] == 0
    code, _, err = run(capsys, trip, "payment", "add", "trip", "dee", "ann", "1.00")
    assert code == 1
    assert err.startswith("error: ")
    assert run(capsys, trip, "payment", "list", "trip") == (0, [], "")


def test_payments_belong_to_their_group(trip, capsys):
    assert run(capsys, trip, "group", "create", "home")[0] == 0
    for name in ["ann", "cy"]:
        assert run(capsys, trip, "member", "add", "home", name)[0] == 0
    assert run(capsys, trip, "payment", "add", "home", "cy", "ann", "2.00")[0] == 0
    assert run(capsys, trip, "payment", "list", "trip") == (0, [], "")
    assert run(capsys, trip, "payment", "list", "home")[1] == ["cy paid ann 2.00"]
    assert run(capsys, trip, "balances", "trip")[1] == ["ann: 6.66", "bob: -1.83", "cy: -4.83"]
    assert run(capsys, trip, "balances", "home")[1] == ["ann: -2.00", "cy: 2.00"]


def test_listing_an_unknown_group_fails(trip, capsys):
    code, out, err = run(capsys, trip, "payment", "list", "nope")
    assert code == 1
    assert out == []
    assert err.startswith("error: ")
