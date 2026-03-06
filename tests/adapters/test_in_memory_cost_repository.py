"""Tests for InMemoryCostRepository."""

from decimal import Decimal

from cloud_cost_slusher.adapters.in_memory_cost_repository import InMemoryCostRepository
from cloud_cost_slusher.domain import CostReport, DateRange, ProjectCost, ProjectCostReport


class TestInMemoryCostRepository:
    def test_returns_configured_report(self, sample_cost_report: CostReport) -> None:
        repo = InMemoryCostRepository(report=sample_cost_report)
        result = repo.get_cost_report(DateRange(start="202403", end="202403"))
        assert result == sample_cost_report
        assert result.total_cost == Decimal("150.50")

    def test_returns_empty_report_when_none_configured(self) -> None:
        repo = InMemoryCostRepository()
        result = repo.get_cost_report(DateRange(start="202403", end="202403"))
        assert result.total_cost == Decimal("0")
        assert result.service_costs == ()
        assert result.period_start == "202403"
        assert result.period_end == "202403"

    def test_get_cost_by_project_returns_configured_report(self) -> None:
        project_report = ProjectCostReport(
            total_cost=Decimal("200.00"),
            project_costs=(
                ProjectCost(project_id="proj-a", cost=Decimal("120.00")),
                ProjectCost(project_id="proj-b", cost=Decimal("80.00")),
            ),
            period_start="202403",
            period_end="202403",
        )
        repo = InMemoryCostRepository(project_report=project_report)
        result = repo.get_cost_by_project(DateRange(start="202403", end="202403"))
        assert result == project_report
        assert result.total_cost == Decimal("200.00")
        assert len(result.project_costs) == 2

    def test_get_cost_by_project_returns_empty_when_none_configured(
        self,
    ) -> None:
        repo = InMemoryCostRepository()
        result = repo.get_cost_by_project(DateRange(start="202403", end="202403"))
        assert result.total_cost == Decimal("0")
        assert result.project_costs == ()
        assert result.period_start == "202403"
        assert result.period_end == "202403"
