from agent_lab.cli import main


def test_cli_reports_not_implemented() -> None:
    assert main([]) == 1
