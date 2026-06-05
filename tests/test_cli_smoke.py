from click.testing import CliRunner

from jobtrack.cli import cli


def test_jobtrack_help() -> None:
    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])

    assert result.exit_code == 0
    assert "JobTrack file-first CLI." in result.output
    assert "generate" in result.output
