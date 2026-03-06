"""Port for cost data retrieval."""

from abc import ABC, abstractmethod

from cloud_cost_slusher.domain import CostReport, DateRange, ProjectCostReport


class CostRepository(ABC):
    """Abstract interface for fetching cost data."""

    @abstractmethod
    def get_cost_report(
        self, date_range: DateRange, *, project_id: str | None = None
    ) -> CostReport:
        """Fetch aggregated cost report for the given date range.

        If project_id is provided, filter costs to that GCP project only.
        """
        ...

    @abstractmethod
    def get_cost_by_project(self, date_range: DateRange) -> ProjectCostReport:
        """Fetch cost report aggregated by GCP project."""
        ...
