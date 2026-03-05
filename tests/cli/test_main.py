"""Tests for CLI commands."""

from typer.testing import CliRunner

from cloud_cost_slusher.cli.main import app


class TestVersion:
    def test_version_flag(self) -> None:
        runner = CliRunner()
        result = runner.invoke(app, ["--version"])
        assert result.exit_code == 0
        assert "0.1.0" in result.stdout
