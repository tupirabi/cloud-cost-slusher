"""Domain entities for cost reporting."""

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class ServiceCost:
    """Cost attributed to a single GCP service."""

    service_name: str
    cost: Decimal
    currency: str = "USD"

    def __post_init__(self) -> None:
        if not self.service_name:
            raise ValueError("service_name cannot be empty")
        if self.cost < 0:
            raise ValueError("cost cannot be negative")


@dataclass(frozen=True)
class CostReport:
    """Aggregated cost report for a time period."""

    total_cost: Decimal
    service_costs: tuple[ServiceCost, ...]
    period_start: str  # YYYYMM format
    period_end: str  # YYYYMM format
    currency: str = "USD"

    def __post_init__(self) -> None:
        if self.total_cost < 0:
            raise ValueError("total_cost cannot be negative")
        if not self.period_start or not self.period_end:
            raise ValueError("period_start and period_end are required")
