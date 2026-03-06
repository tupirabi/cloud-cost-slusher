"""Tests for GCPBigQueryCostRepository (mocked)."""

from decimal import Decimal
from unittest.mock import MagicMock


from cloud_cost_slusher.adapters.gcp_bigquery_cost_repository import GCPBigQueryCostRepository
from cloud_cost_slusher.domain import DateRange


class TestGCPBigQueryCostRepository:
    def test_get_cost_report_returns_aggregated_costs(self) -> None:
        mock_row = MagicMock()
        mock_row.service_name = "Compute Engine"
        mock_row.net_cost = 100.50

        mock_row2 = MagicMock()
        mock_row2.service_name = "Cloud Storage"
        mock_row2.net_cost = 25.25

        mock_result = MagicMock()
        mock_result.__iter__ = lambda self: iter([mock_row, mock_row2])

        mock_client = MagicMock()
        mock_client.query.return_value.result.return_value = mock_result

        repo = GCPBigQueryCostRepository(
            project_id="my-project",
            dataset_id="billing_export",
            billing_account_id="012345-6789AB-CDEF01",
            client=mock_client,
        )

        result = repo.get_cost_report(DateRange(start="202403", end="202403"))

        assert result.total_cost == Decimal("125.75")
        assert len(result.service_costs) == 2
        assert result.service_costs[0].service_name == "Compute Engine"
        assert result.service_costs[0].cost == Decimal("100.50")
        assert result.service_costs[1].service_name == "Cloud Storage"
        assert result.service_costs[1].cost == Decimal("25.25")
        assert result.period_start == "202403"
        assert result.period_end == "202403"

    def test_billing_account_id_normalizes_dashes(self) -> None:
        mock_result = MagicMock()
        mock_result.__iter__ = lambda self: iter([])

        mock_client = MagicMock()
        mock_client.query.return_value.result.return_value = mock_result

        repo = GCPBigQueryCostRepository(
            project_id="p",
            dataset_id="d",
            billing_account_id="012345-6789AB-CDEF01",
            client=mock_client,
        )

        repo.get_cost_report(DateRange(start="202403", end="202403"))

        call_args = mock_client.query.call_args[0][0]
        assert "gcp_billing_export_v1_0123456789ABCDEF01" in call_args

    def test_get_cost_report_with_project_filter_includes_project_condition(
        self,
    ) -> None:
        mock_result = MagicMock()
        mock_result.__iter__ = lambda self: iter([])

        mock_client = MagicMock()
        mock_client.query.return_value.result.return_value = mock_result

        repo = GCPBigQueryCostRepository(
            project_id="p",
            dataset_id="d",
            billing_account_id="012345-6789AB-CDEF01",
            client=mock_client,
        )

        repo.get_cost_report(
            DateRange(start="202403", end="202403"),
            project_id="my-target-project",
        )

        call_args = mock_client.query.call_args[0][0]
        assert "project.id = @project_id" in call_args
        job_config = mock_client.query.call_args[1]["job_config"]
        param_names = [p.name for p in job_config.query_parameters]
        assert "project_id" in param_names

    def test_get_cost_by_project_returns_aggregated_by_project(
        self,
    ) -> None:
        mock_row = MagicMock()
        mock_row.project_id = "proj-a"
        mock_row.net_cost = 80.00

        mock_row2 = MagicMock()
        mock_row2.project_id = "proj-b"
        mock_row2.net_cost = 45.50

        mock_result = MagicMock()
        mock_result.__iter__ = lambda self: iter([mock_row, mock_row2])

        mock_client = MagicMock()
        mock_client.query.return_value.result.return_value = mock_result

        repo = GCPBigQueryCostRepository(
            project_id="p",
            dataset_id="d",
            billing_account_id="012345-6789AB-CDEF01",
            client=mock_client,
        )

        result = repo.get_cost_by_project(DateRange(start="202403", end="202403"))

        assert result.total_cost == Decimal("125.50")
        assert len(result.project_costs) == 2
        assert result.project_costs[0].project_id == "proj-a"
        assert result.project_costs[0].cost == Decimal("80.00")
        assert result.project_costs[1].project_id == "proj-b"
        assert result.project_costs[1].cost == Decimal("45.50")
        call_args = mock_client.query.call_args[0][0]
        assert "project.id" in call_args or "project_id" in call_args
        assert "GROUP BY" in call_args
