from splitter.cli import main


def run(db, *args):
    return main(["--db", str(db), *args])


def test_cli_end_to_end(tmp_path, capsys):
    db = tmp_path / "splitter.db"
    assert run(db, "group", "create", "trip") == 0
    for name in ["ann", "bob", "cy"]:
        assert run(db, "member", "add", "trip", name) == 0
    assert run(db, "expense", "add", "trip", "dinner", "10.00", "--paid-by", "ann") == 0
    taxi = ["taxi", "3", "--paid-by", "bob", "--among", "bob,cy"]
    assert run(db, "expense", "add", "trip", *taxi) == 0
    capsys.readouterr()

    assert run(db, "balances", "trip") == 0
    assert capsys.readouterr().out.splitlines() == [
        "ann: 6.66",
        "bob: -1.83",
        "cy: -4.83",
    ]

    assert run(db, "settle", "trip") == 0
    assert capsys.readouterr().out.splitlines() == [
        "cy pays ann 4.83",
        "bob pays ann 1.83",
    ]


def test_cli_reports_errors_without_a_traceback(tmp_path, capsys):
    db = tmp_path / "splitter.db"
    assert run(db, "balances", "nope") == 1
    assert "no group named 'nope'" in capsys.readouterr().err
    run(db, "group", "create", "trip")
    assert run(db, "expense", "add", "trip", "x", "1.234", "--paid-by", "ann") == 1
    assert "amount" in capsys.readouterr().err
