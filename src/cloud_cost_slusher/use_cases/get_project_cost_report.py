"""Use case: retrieve cost report aggregated by project."""

from cloud_cost_slusher.domain import DateRange, ProjectCostReport
from cloud_cost_slusher.ports import CostRepository


class GetProjectCostReportUseCase:
    """Retrieves cost report aggregated by GCP project."""

    def __init__(self, cost_repository: CostRepository) -> None:
        self._repository = cost_repository

    def execute(self, date_range: DateRange) -> ProjectCostReport:
        """Fetch and return cost report by project."""
        return self._repository.get_cost_by_project(date_range)
