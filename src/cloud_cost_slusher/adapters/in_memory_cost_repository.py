"""In-memory cost repository for testing."""

from decimal import Decimal

from cloud_cost_slusher.domain import CostReport, DateRange
from cloud_cost_slusher.ports import CostRepository


class InMemoryCostRepository(CostRepository):
    """In-memory implementation for tests (no GCP required)."""

    def __init__(self, report: CostReport | None = None) -> None:
        self._report = report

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
