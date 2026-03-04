"""Port for cost data retrieval."""

from abc import ABC, abstractmethod

from cloud_cost_slusher.domain import CostReport, DateRange


class CostRepository(ABC):
    """Abstract interface for fetching cost data."""

    @abstractmethod
    def get_cost_report(self, date_range: DateRange) -> CostReport:
        """Fetch aggregated cost report for the given date range."""
        ...
