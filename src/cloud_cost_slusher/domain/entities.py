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

    def filter_by_min_cost(self, min_cost: Decimal) -> "CostReport":
        """Return a new report with only services costing at least min_cost."""
        if min_cost < 0:
            raise ValueError("min_cost cannot be negative")
        filtered = tuple(sc for sc in self.service_costs if sc.cost >= min_cost)
        new_total = sum((sc.cost for sc in filtered), Decimal("0"))
        return CostReport(
            total_cost=new_total,
            service_costs=filtered,
            period_start=self.period_start,
            period_end=self.period_end,
            currency=self.currency,
        )


@dataclass(frozen=True)
class ProjectCost:
    """Cost attributed to a single GCP project."""

    project_id: str
    cost: Decimal
    currency: str = "USD"

    def __post_init__(self) -> None:
        if not self.project_id:
            raise ValueError("project_id cannot be empty")
        if self.cost < 0:
            raise ValueError("cost cannot be negative")


@dataclass(frozen=True)
class ProjectCostReport:
    """Cost report aggregated by GCP project."""

    total_cost: Decimal
    project_costs: tuple[ProjectCost, ...]
    period_start: str  # YYYYMM format
    period_end: str  # YYYYMM format
    currency: str = "USD"

    def __post_init__(self) -> None:
        if self.total_cost < 0:
            raise ValueError("total_cost cannot be negative")
        if not self.period_start or not self.period_end:
            raise ValueError("period_start and period_end are required")

    def filter_by_min_cost(self, min_cost: Decimal) -> "ProjectCostReport":
        """Return a new report with only projects costing at least min_cost."""
        if min_cost < 0:
            raise ValueError("min_cost cannot be negative")
        filtered = tuple(pc for pc in self.project_costs if pc.cost >= min_cost)
        new_total = sum((pc.cost for pc in filtered), Decimal("0"))
        return ProjectCostReport(
            total_cost=new_total,
            project_costs=filtered,
            period_start=self.period_start,
            period_end=self.period_end,
            currency=self.currency,
        )


@dataclass(frozen=True)
class CostAnomaly:
    """Detected cost spike for a service compared to previous period."""

    service_name: str
    current_cost: Decimal
    previous_cost: Decimal
    delta: Decimal
    delta_pct: Decimal

    def __post_init__(self) -> None:
        if not self.service_name:
            raise ValueError("service_name cannot be empty")
