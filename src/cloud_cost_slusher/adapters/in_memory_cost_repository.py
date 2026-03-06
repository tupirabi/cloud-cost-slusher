"""In-memory cost repository for testing."""

from decimal import Decimal

from cloud_cost_slusher.domain import CostReport, DateRange, ProjectCostReport
from cloud_cost_slusher.ports import CostRepository


class InMemoryCostRepository(CostRepository):
    """In-memory implementation for tests (no GCP required)."""

    def __init__(
        self,
        report: CostReport | None = None,
        project_report: ProjectCostReport | None = None,
    ) -> None:
        self._report = report
        self._project_report = project_report

    def get_cost_report(
        self, date_range: DateRange, *, project_id: str | None = None
    ) -> CostReport:
        """Return pre-configured report (ignores date_range and project_id for tests)."""
        if self._report is None:
            return CostReport(
                total_cost=Decimal("0"),
                service_costs=(),
                period_start=date_range.start,
                period_end=date_range.end,
            )
        return self._report

    def get_cost_by_project(self, date_range: DateRange) -> ProjectCostReport:
        """Return pre-configured project report (ignores date_range for tests)."""
        if self._project_report is None:
            return ProjectCostReport(
                total_cost=Decimal("0"),
                project_costs=(),
                period_start=date_range.start,
                period_end=date_range.end,
            )
        return self._project_report
