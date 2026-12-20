"""Command line: python -m splitter --db trip.db <command> ...

    group create NAME
    member add GROUP NAME
    expense add GROUP DESCRIPTION AMOUNT --paid-by NAME [--among A,B,...]
    balances GROUP
    settle GROUP
"""

import argparse
import sqlite3
import sys

from splitter.ledger import Expense, balances, settle_up
from splitter.money import format_cents, parse_amount
from splitter.store import Store


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="splitter", description="Split shared expenses.")
    parser.add_argument("--db", default="splitter.db", help="SQLite file (default: splitter.db)")
    commands = parser.add_subparsers(dest="command", required=True)

    group = commands.add_parser("group").add_subparsers(dest="action", required=True)
    group.add_parser("create").add_argument("name")

    member = commands.add_parser("member").add_subparsers(dest="action", required=True)
    member_add = member.add_parser("add")
    member_add.add_argument("group")
    member_add.add_argument("name")

    expense = commands.add_parser("expense").add_subparsers(dest="action", required=True)
    expense_add = expense.add_parser("add")
    expense_add.add_argument("group")
    expense_add.add_argument("description")
    expense_add.add_argument("amount", help="for example 12.34")
    expense_add.add_argument("--paid-by", required=True)
    expense_add.add_argument("--among", help="comma-separated names (default: everyone)")

    commands.add_parser("balances").add_argument("group")
    commands.add_parser("settle").add_argument("group")
    return parser


def run(store: Store, args: argparse.Namespace) -> None:
    match args.command:
        case "group":
            store.create_group(args.name)
        case "member":
            store.add_member(args.group, args.name)
        case "expense":
            among = args.among.split(",") if args.among else store.members(args.group)
            amount = parse_amount(args.amount)
            store.add_expense(
                args.group, Expense.split_evenly(args.description, amount, args.paid_by, among)
            )
        case "balances":
            result = balances(store.members(args.group), store.expenses(args.group))
            for name, cents in result.items():
                print(f"{name}: {format_cents(cents)}")
        case "settle":
            result = balances(store.members(args.group), store.expenses(args.group))
            for transfer in settle_up(result):
                print(f"{transfer.payer} pays {transfer.payee} {format_cents(transfer.cents)}")


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        with Store.open(args.db) as store:
            run(store, args)
    except (KeyError, ValueError, sqlite3.IntegrityError) as error:
        message = error.args[0] if isinstance(error, KeyError) else str(error)
        print(f"error: {message}", file=sys.stderr)
        return 1
    return 0
