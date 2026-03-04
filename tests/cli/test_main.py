"""Tests for CLI period parsing and commands."""

from unittest.mock import patch

from typer.testing import CliRunner

from cloud_cost_slusher.cli.main import _parse_period, app
from cloud_cost_slusher.domain import DateRange


class TestParsePeriod:
    def test_single_month(self) -> None:
        result = _parse_period("202403")
        assert result == DateRange(start="202403", end="202403")

    def test_month_range(self) -> None:
        result = _parse_period("202401-202403")
        assert result == DateRange(start="202401", end="202403")

    @patch("cloud_cost_slusher.cli.main.datetime")
    def test_7d_uses_current_month(self, mock_dt: object) -> None:
        from unittest.mock import MagicMock

        mock_now = MagicMock()
        mock_now.year = 2024
        mock_now.month = 3
        mock_dt.utcnow.return_value = mock_now

        result = _parse_period("7d")
        assert result.start == "202403"
        assert result.end == "202403"


class TestVersion:
    def test_version_flag(self) -> None:
        runner = CliRunner()
        result = runner.invoke(app, ["--version"])
        assert result.exit_code == 0
        assert "0.1.0" in result.stdout
