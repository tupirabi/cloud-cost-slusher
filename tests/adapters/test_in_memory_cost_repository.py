"""Tests for InMemoryCostRepository."""

from decimal import Decimal

import pytest

from cloud_cost_slusher.adapters.in_memory_cost_repository import InMemoryCostRepository
from cloud_cost_slusher.domain import CostReport, DateRange, ServiceCost


class TestInMemoryCostRepository:
    def test_returns_configured_report(self, sample_cost_report: CostReport) -> None:
        repo = InMemoryCostRepository(report=sample_cost_report)
        result = repo.get_cost_report(DateRange(start="202403", end="202403"))
        assert result == sample_cost_report
        assert result.total_cost == Decimal("150.50")

    def test_returns_empty_report_when_none_configured(self) -> None:
        repo = InMemoryCostRepository()
        result = repo.get_cost_report(DateRange(start="202403", end="202403"))
        assert result.total_cost == Decimal("0")
        assert result.service_costs == ()
        assert result.period_start == "202403"
        assert result.period_end == "202403"
