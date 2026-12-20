"""SQLite storage for groups, members and expenses.

One expense is one row in `expenses` plus one row per member in `shares`, so
uneven splits are stored exactly as computed, never recomputed on read.
"""

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from splitter.ledger import Expense

SCHEMA = """
CREATE TABLE IF NOT EXISTS groups (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS members (
    id INTEGER PRIMARY KEY,
    group_id INTEGER NOT NULL REFERENCES groups(id),
    name TEXT NOT NULL,
    UNIQUE (group_id, name)
);
CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY,
    group_id INTEGER NOT NULL REFERENCES groups(id),
    description TEXT NOT NULL,
    amount_cents INTEGER NOT NULL CHECK (amount_cents >= 0),
    paid_by INTEGER NOT NULL REFERENCES members(id)
);
CREATE TABLE IF NOT EXISTS shares (
    expense_id INTEGER NOT NULL REFERENCES expenses(id),
    member_id INTEGER NOT NULL REFERENCES members(id),
    cents INTEGER NOT NULL,
    PRIMARY KEY (expense_id, member_id)
);
"""


class Store:
    def __init__(self, conn: sqlite3.Connection) -> None:
        self.conn = conn

    @classmethod
    @contextmanager
    def open(cls, path: str | Path) -> Iterator["Store"]:
        conn = sqlite3.connect(path)
        try:
            conn.execute("PRAGMA foreign_keys = ON")
            conn.executescript(SCHEMA)
            yield cls(conn)
        finally:
            conn.close()

    def create_group(self, name: str) -> None:
        with self.conn:
            self.conn.execute("INSERT INTO groups (name) VALUES (?)", (name,))

    def add_member(self, group: str, name: str) -> None:
        group_id = self._group_id(group)
        with self.conn:
            self.conn.execute(
                "INSERT INTO members (group_id, name) VALUES (?, ?)", (group_id, name)
            )

    def members(self, group: str) -> list[str]:
        rows = self.conn.execute(
            "SELECT name FROM members WHERE group_id = ? ORDER BY id", (self._group_id(group),)
        )
        return [name for (name,) in rows]

    def add_expense(self, group: str, expense: Expense) -> None:
        group_id = self._group_id(group)
        ids = self._member_ids(group_id)
        for name in [expense.paid_by, *expense.shares]:
            if name not in ids:
                raise KeyError(f"no member named {name!r} in group {group!r}")
        with self.conn:  # one transaction: the expense and all its shares, or nothing
            cursor = self.conn.execute(
                "INSERT INTO expenses (group_id, description, amount_cents, paid_by)"
                " VALUES (?, ?, ?, ?)",
                (group_id, expense.description, expense.amount_cents, ids[expense.paid_by]),
            )
            self.conn.executemany(
                "INSERT INTO shares (expense_id, member_id, cents) VALUES (?, ?, ?)",
                [(cursor.lastrowid, ids[name], cents) for name, cents in expense.shares.items()],
            )

    def expenses(self, group: str) -> list[Expense]:
        group_id = self._group_id(group)
        rows = self.conn.execute(
            "SELECT e.id, e.description, e.amount_cents, m.name FROM expenses e"
            " JOIN members m ON m.id = e.paid_by WHERE e.group_id = ? ORDER BY e.id",
            (group_id,),
        ).fetchall()
        result = []
        for expense_id, description, amount_cents, paid_by in rows:
            shares = self.conn.execute(
                "SELECT m.name, s.cents FROM shares s JOIN members m ON m.id = s.member_id"
                " WHERE s.expense_id = ? ORDER BY m.id",
                (expense_id,),
            )
            result.append(Expense(description, amount_cents, paid_by, dict(shares.fetchall())))
        return result

    def _group_id(self, name: str) -> int:
        row = self.conn.execute("SELECT id FROM groups WHERE name = ?", (name,)).fetchone()
        if row is None:
            raise KeyError(f"no group named {name!r}")
        group_id: int = row[0]
        return group_id

    def _member_ids(self, group_id: int) -> dict[str, int]:
        rows = self.conn.execute("SELECT name, id FROM members WHERE group_id = ?", (group_id,))
        return dict(rows.fetchall())
