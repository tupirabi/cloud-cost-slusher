"""Tests for CLI commands."""

import json
from decimal import Decimal
from unittest.mock import MagicMock, patch

from typer.testing import CliRunner

from cloud_cost_slusher.cli.main import app
from cloud_cost_slusher.domain import CostReport, ServiceCost


class TestVersion:
    def test_version_flag(self) -> None:
        runner = CliRunner()
        result = runner.invoke(app, ["--version"])
        assert result.exit_code == 0
        assert "0.1.0" in result.stdout


class TestReportOutput:
    @patch("cloud_cost_slusher.cli.main.GCPBigQueryCostRepository")
    def test_report_output_json(self, mock_repo_class: MagicMock) -> None:
        mock_repo = MagicMock()
        mock_repo.get_cost_report.return_value = CostReport(
            total_cost=Decimal("100.50"),
            service_costs=(
                ServiceCost(service_name="Compute Engine", cost=Decimal("80.40")),
                ServiceCost(service_name="Cloud Storage", cost=Decimal("20.10")),
            ),
            period_start="202403",
            period_end="202403",
        )
        mock_repo_class.return_value = mock_repo

        runner = CliRunner()
        result = runner.invoke(
            app,
            [
                "report",
                "--output",
                "json",
                "--project",
                "p",
                "--dataset",
                "d",
                "--billing-account",
                "b",
            ],
        )

        assert result.exit_code == 0
        data = json.loads(result.stdout)
        assert data["total_cost"] == 100.5
        assert data["currency"] == "USD"
        assert data["period_start"] == "202403"
        assert data["period_end"] == "202403"
        assert len(data["service_costs"]) == 2
        assert data["service_costs"][0]["service_name"] == "Compute Engine"
        assert data["service_costs"][0]["cost"] == 80.4

    @patch("cloud_cost_slusher.cli.main.GCPBigQueryCostRepository")
    def test_report_top_limits_services(self, mock_repo_class: MagicMock) -> None:
        mock_repo = MagicMock()
        mock_repo.get_cost_report.return_value = CostReport(
            total_cost=Decimal("100.50"),
            service_costs=(
                ServiceCost(service_name="Compute Engine", cost=Decimal("80.40")),
                ServiceCost(service_name="Cloud Storage", cost=Decimal("20.10")),
            ),
            period_start="202403",
            period_end="202403",
        )
        mock_repo_class.return_value = mock_repo

        runner = CliRunner()
        result = runner.invoke(
            app,
            [
                "report",
                "--top",
                "1",
                "--project",
                "p",
                "--dataset",
                "d",
                "--billing-account",
                "b",
            ],
        )

        assert result.exit_code == 0
        assert "Compute Engine" in result.stdout
        assert "Cloud Storage" not in result.stdout
        assert "Total: $100.50" in result.stdout

    @patch("cloud_cost_slusher.cli.main.GCPBigQueryCostRepository")
    def test_report_top_with_json(self, mock_repo_class: MagicMock) -> None:
        mock_repo = MagicMock()
        mock_repo.get_cost_report.return_value = CostReport(
            total_cost=Decimal("100.50"),
            service_costs=(
                ServiceCost(service_name="Compute Engine", cost=Decimal("80.40")),
                ServiceCost(service_name="Cloud Storage", cost=Decimal("20.10")),
            ),
            period_start="202403",
            period_end="202403",
        )
        mock_repo_class.return_value = mock_repo

        runner = CliRunner()
        result = runner.invoke(
            app,
            [
                "report",
                "--output",
                "json",
                "--top",
                "1",
                "--project",
                "p",
                "--dataset",
                "d",
                "--billing-account",
                "b",
            ],
        )

        assert result.exit_code == 0
        data = json.loads(result.stdout)
        assert len(data["service_costs"]) == 1
        assert data["service_costs"][0]["service_name"] == "Compute Engine"

    @patch("cloud_cost_slusher.cli.main.GCPBigQueryCostRepository")
    def test_report_top_invalid_raises(self, mock_repo_class: MagicMock) -> None:
        mock_repo = MagicMock()
        mock_repo.get_cost_report.return_value = CostReport(
            total_cost=Decimal("0"),
            service_costs=(),
            period_start="202403",
            period_end="202403",
        )
        mock_repo_class.return_value = mock_repo

        runner = CliRunner()
        result = runner.invoke(
            app,
            [
                "report",
                "--top",
                "0",
                "--project",
                "p",
                "--dataset",
                "d",
                "--billing-account",
                "b",
            ],
        )

        assert result.exit_code != 0
        assert "must be >= 1" in (result.stdout + result.stderr)

    @patch("cloud_cost_slusher.cli.main.GCPBigQueryCostRepository")
    def test_report_invalid_output_raises(self, mock_repo_class: MagicMock) -> None:
        mock_repo = MagicMock()
        mock_repo.get_cost_report.return_value = CostReport(
            total_cost=Decimal("0"),
            service_costs=(),
            period_start="202403",
            period_end="202403",
        )
        mock_repo_class.return_value = mock_repo

        runner = CliRunner()
        result = runner.invoke(
            app,
            [
                "report",
                "--output",
                "xml",
                "--project",
                "p",
                "--dataset",
                "d",
                "--billing-account",
                "b",
            ],
        )

        assert result.exit_code != 0
        assert "text" in (result.stdout + result.stderr)
        assert "json" in (result.stdout + result.stderr)

    @patch("cloud_cost_slusher.cli.main.GCPBigQueryCostRepository")
    def test_report_min_cost_filters_services(self, mock_repo_class: MagicMock) -> None:
        mock_repo = MagicMock()
        mock_repo.get_cost_report.return_value = CostReport(
            total_cost=Decimal("100.50"),
            service_costs=(
                ServiceCost(service_name="Compute Engine", cost=Decimal("80.40")),
                ServiceCost(service_name="Cloud Storage", cost=Decimal("20.10")),
            ),
            period_start="202403",
            period_end="202403",
        )
        mock_repo_class.return_value = mock_repo

        runner = CliRunner()
        result = runner.invoke(
            app,
            [
                "report",
                "--min-cost",
                "50",
                "--project",
                "p",
                "--dataset",
                "d",
                "--billing-account",
                "b",
            ],
        )

        assert result.exit_code == 0
        assert "Compute Engine" in result.stdout
        assert "Cloud Storage" not in result.stdout
        assert "Total: $80.40" in result.stdout

    @patch("cloud_cost_slusher.cli.main.GCPBigQueryCostRepository")
    def test_report_min_cost_invalid_raises(self, mock_repo_class: MagicMock) -> None:
        mock_repo = MagicMock()
        mock_repo.get_cost_report.return_value = CostReport(
            total_cost=Decimal("0"),
            service_costs=(),
            period_start="202403",
            period_end="202403",
        )
        mock_repo_class.return_value = mock_repo

        runner = CliRunner()
        result = runner.invoke(
            app,
            [
                "report",
                "--min-cost",
                "-1",
                "--project",
                "p",
                "--dataset",
                "d",
                "--billing-account",
                "b",
            ],
        )

        assert result.exit_code != 0
        assert ">= 0" in (result.stdout + result.stderr)

    @patch("cloud_cost_slusher.cli.main.GCPBigQueryCostRepository")
    def test_report_by_project_shows_project_breakdown(
        self, mock_repo_class: MagicMock
    ) -> None:
        from cloud_cost_slusher.domain import ProjectCost, ProjectCostReport

        mock_repo = MagicMock()
        mock_repo.get_cost_by_project.return_value = ProjectCostReport(
            total_cost=Decimal("200.00"),
            project_costs=(
                ProjectCost(project_id="proj-a", cost=Decimal("120.00")),
                ProjectCost(project_id="proj-b", cost=Decimal("80.00")),
            ),
            period_start="202403",
            period_end="202403",
        )
        mock_repo_class.return_value = mock_repo

        runner = CliRunner()
        result = runner.invoke(
            app,
            [
                "report",
                "--by",
                "project",
                "--project",
                "p",
                "--dataset",
                "d",
                "--billing-account",
                "b",
            ],
        )

        assert result.exit_code == 0
        assert "By project:" in result.stdout
        assert "proj-a" in result.stdout
        assert "proj-b" in result.stdout
        assert "Total: $200.00" in result.stdout

    @patch("cloud_cost_slusher.cli.main.GCPBigQueryCostRepository")
    def test_report_by_project_json_output(self, mock_repo_class: MagicMock) -> None:
        from cloud_cost_slusher.domain import ProjectCost, ProjectCostReport

        mock_repo = MagicMock()
        mock_repo.get_cost_by_project.return_value = ProjectCostReport(
            total_cost=Decimal("100.00"),
            project_costs=(
                ProjectCost(project_id="my-project", cost=Decimal("100.00")),
            ),
            period_start="202403",
            period_end="202403",
        )
        mock_repo_class.return_value = mock_repo

        runner = CliRunner()
        result = runner.invoke(
            app,
            [
                "report",
                "--by",
                "project",
                "--output",
                "json",
                "--project",
                "p",
                "--dataset",
                "d",
                "--billing-account",
                "b",
            ],
        )

        assert result.exit_code == 0
        data = json.loads(result.stdout)
        assert data["total_cost"] == 100.0
        assert "project_costs" in data
        assert len(data["project_costs"]) == 1
        assert data["project_costs"][0]["project_id"] == "my-project"
        assert data["project_costs"][0]["cost"] == 100.0

    def test_report_invalid_by_raises(self) -> None:
        runner = CliRunner()
        result = runner.invoke(
            app,
            [
                "report",
                "--by",
                "region",
                "--project",
                "p",
                "--dataset",
                "d",
                "--billing-account",
                "b",
            ],
        )

        assert result.exit_code != 0
        assert "service" in (result.stdout + result.stderr)
        assert "project" in (result.stdout + result.stderr)
