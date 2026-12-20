"""Expenses, balances and the settle-up plan. Pure functions, no storage."""

from dataclasses import dataclass

from splitter import money


@dataclass(frozen=True)
class Expense:
    """One payment by `paid_by`, owed by the members in `shares` (cents each)."""

    description: str
    amount_cents: int
    paid_by: str
    shares: dict[str, int]

    def __post_init__(self) -> None:
        if sum(self.shares.values()) != self.amount_cents:
            raise ValueError(
                f"shares of {self.description!r} add up to {sum(self.shares.values())}, "
                f"not {self.amount_cents}"
            )

    @classmethod
    def split_evenly(
        cls, description: str, amount_cents: int, paid_by: str, among: list[str]
    ) -> "Expense":
        parts = money.split_evenly(amount_cents, len(among))
        return cls(description, amount_cents, paid_by, dict(zip(among, parts, strict=True)))

    @classmethod
    def split_by_weights(
        cls, description: str, amount_cents: int, paid_by: str, weights: dict[str, int]
    ) -> "Expense":
        parts = money.split_by_weights(amount_cents, list(weights.values()))
        return cls(description, amount_cents, paid_by, dict(zip(weights, parts, strict=True)))


@dataclass(frozen=True, order=True)
class Transfer:
    payer: str
    payee: str
    cents: int


def balances(members: list[str], expenses: list[Expense]) -> dict[str, int]:
    """Net position per member: positive means the group owes them.

    The payer is credited the whole amount and everyone is debited their
    share, so the balances of a group always sum to zero.
    """
    result = dict.fromkeys(members, 0)
    for expense in expenses:
        result[expense.paid_by] += expense.amount_cents
        for member, share in expense.shares.items():
            result[member] -= share
    return result


def settle_up(balance: dict[str, int]) -> list[Transfer]:
    """A list of payments that brings every balance to zero.

    Greedy: the member who owes the most pays the member owed the most, as
    much as one of them needs, until nobody is left. Each round clears at
    least one member, so the plan has at most len(balance) - 1 transfers.
    It is not always the fewest possible transfers, but it is close and easy
    to check by hand.
    """
    if sum(balance.values()) != 0:
        raise ValueError("balances must sum to zero")
    owed = {m: c for m, c in balance.items() if c > 0}
    owing = {m: -c for m, c in balance.items() if c < 0}
    plan: list[Transfer] = []
    while owed and owing:
        payee = max(owed, key=lambda m: (owed[m], m))
        payer = max(owing, key=lambda m: (owing[m], m))
        cents = min(owed[payee], owing[payer])
        plan.append(Transfer(payer, payee, cents))
        owed[payee] -= cents
        owing[payer] -= cents
        if owed[payee] == 0:
            del owed[payee]
        if owing[payer] == 0:
            del owing[payer]
    return plan
