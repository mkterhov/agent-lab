import pytest

from splitter.ledger import Expense, Transfer, balances, settle_up


def make_expense(paid_by, amount, among):
    return Expense.split_evenly("test", amount, paid_by, among)


def test_expense_shares_add_up_to_the_amount():
    expense = make_expense("ann", 1000, ["ann", "bob", "cy"])
    assert sum(expense.shares.values()) == 1000


def test_expense_rejects_shares_that_do_not_add_up():
    with pytest.raises(ValueError):
        Expense("bad", 1000, "ann", {"ann": 500, "bob": 400})


def test_balances_for_one_expense():
    expense = make_expense("ann", 900, ["ann", "bob", "cy"])
    assert balances(["ann", "bob", "cy"], [expense]) == {"ann": 600, "bob": -300, "cy": -300}


def test_balances_sum_to_zero():
    members = ["ann", "bob", "cy", "dee"]
    expenses = [
        make_expense("ann", 1000, members),
        make_expense("bob", 777, ["bob", "cy", "dee"]),
        make_expense("cy", 1, ["ann", "bob"]),
        Expense.split_by_weights("rent", 100001, "dee", {"ann": 2, "bob": 1, "cy": 1, "dee": 3}),
    ]
    result = balances(members, expenses)
    assert sum(result.values()) == 0
    assert set(result) == set(members)


def test_member_with_no_expenses_has_zero_balance():
    assert balances(["ann", "bob"], [make_expense("ann", 500, ["ann"])]) == {"ann": 0, "bob": 0}


def test_settle_up_simple():
    plan = settle_up({"ann": 600, "bob": -300, "cy": -300})
    assert sorted(plan) == [Transfer("bob", "ann", 300), Transfer("cy", "ann", 300)]


def apply(balance, plan):
    after = dict(balance)
    for transfer in plan:
        after[transfer.payer] += transfer.cents
        after[transfer.payee] -= transfer.cents
    return after


def test_settle_up_plan_clears_every_balance():
    members = ["ann", "bob", "cy", "dee", "eve"]
    expenses = [
        make_expense("ann", 4500, members),
        make_expense("bob", 1333, ["ann", "bob", "cy"]),
        make_expense("eve", 999, ["dee", "eve"]),
        make_expense("cy", 10, ["ann", "bob", "cy", "dee"]),
    ]
    balance = balances(members, expenses)
    plan = settle_up(balance)
    assert all(amount == 0 for amount in apply(balance, plan).values())
    assert all(transfer.cents > 0 for transfer in plan)
    assert len(plan) <= len(members) - 1


def test_settle_up_of_settled_group_is_empty():
    assert settle_up({"ann": 0, "bob": 0}) == []


def test_settle_up_rejects_balances_that_do_not_sum_to_zero():
    with pytest.raises(ValueError):
        settle_up({"ann": 100, "bob": -50})
