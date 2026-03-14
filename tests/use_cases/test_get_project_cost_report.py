"""Tests for GetProjectCostReportUseCase."""

from decimal import Decimal

from cloud_cost_slusher.adapters.in_memory_cost_repository import InMemoryCostRepository
from cloud_cost_slusher.domain import DateRange, ProjectCost, ProjectCostReport
from cloud_cost_slusher.use_cases import GetProjectCostReportUseCase


class TestGetProjectCostReportUseCase:
    def test_execute_returns_project_report_from_repository(self) -> None:
        project_report = ProjectCostReport(
            total_cost=Decimal("150.00"),
            project_costs=(
                ProjectCost(project_id="proj-a", cost=Decimal("100.00")),
                ProjectCost(project_id="proj-b", cost=Decimal("50.00")),
            ),
            period_start="202403",
            period_end="202403",
        )
        repo = InMemoryCostRepository(project_report=project_report)
        use_case = GetProjectCostReportUseCase(cost_repository=repo)

        result = use_case.execute(DateRange(start="202403", end="202403"))

        assert result == project_report
        assert result.total_cost == Decimal("150.00")
        assert len(result.project_costs) == 2
