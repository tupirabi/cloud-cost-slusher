"""Pytest fixtures."""

from decimal import Decimal

import pytest

from cloud_cost_slusher.domain import CostReport, DateRange, ServiceCost


@pytest.fixture
def sample_date_range() -> DateRange:
    return DateRange(start="202403", end="202403")


@pytest.fixture
def sample_cost_report() -> CostReport:
    return CostReport(
        total_cost=Decimal("150.50"),
        service_costs=(
            ServiceCost(service_name="Compute Engine", cost=Decimal("100.00")),
            ServiceCost(service_name="Cloud Storage", cost=Decimal("35.25")),
            ServiceCost(service_name="BigQuery", cost=Decimal("15.25")),
        ),
        period_start="202403",
        period_end="202403",
    )
