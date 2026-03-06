"""Use case: retrieve and return cost report."""

from cloud_cost_slusher.domain import CostReport, DateRange
from cloud_cost_slusher.ports import CostRepository


class GetCostReportUseCase:
    """Retrieves cost report for a given date range."""

    def __init__(self, cost_repository: CostRepository) -> None:
        self._repository = cost_repository

    def execute(
        self, date_range: DateRange, *, project_id: str | None = None
    ) -> CostReport:
        """Fetch and return cost report."""
        return self._repository.get_cost_report(date_range, project_id=project_id)
