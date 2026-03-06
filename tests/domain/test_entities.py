"""Tests for domain entities."""

from decimal import Decimal

import pytest

from cloud_cost_slusher.domain import CostReport, ServiceCost


class TestServiceCost:
    def test_valid_creation(self) -> None:
        sc = ServiceCost(service_name="Compute Engine", cost=Decimal("10.50"))
        assert sc.service_name == "Compute Engine"
        assert sc.cost == Decimal("10.50")
        assert sc.currency == "USD"

    def test_empty_service_name_raises(self) -> None:
        with pytest.raises(ValueError, match="service_name cannot be empty"):
            ServiceCost(service_name="", cost=Decimal("10"))

    def test_negative_cost_raises(self) -> None:
        with pytest.raises(ValueError, match="cost cannot be negative"):
            ServiceCost(service_name="Test", cost=Decimal("-1"))

    def test_zero_cost_allowed(self) -> None:
        sc = ServiceCost(service_name="Test", cost=Decimal("0"))
        assert sc.cost == 0


class TestCostReport:
    def test_valid_creation(self) -> None:
        report = CostReport(
            total_cost=Decimal("100"),
            service_costs=(ServiceCost("A", Decimal("50")), ServiceCost("B", Decimal("50"))),
            period_start="202401",
            period_end="202403",
        )
        assert report.total_cost == Decimal("100")
        assert len(report.service_costs) == 2

    def test_negative_total_raises(self) -> None:
        with pytest.raises(ValueError, match="total_cost cannot be negative"):
            CostReport(
                total_cost=Decimal("-1"),
                service_costs=(),
                period_start="202401",
                period_end="202401",
            )

    def test_empty_period_raises(self) -> None:
        with pytest.raises(ValueError, match="period_start and period_end"):
            CostReport(
                total_cost=Decimal("0"),
                service_costs=(),
                period_start="",
                period_end="202401",
            )

    def test_filter_by_min_cost(self) -> None:
        report = CostReport(
            total_cost=Decimal("100"),
            service_costs=(
                ServiceCost("A", Decimal("60")),
                ServiceCost("B", Decimal("25")),
                ServiceCost("C", Decimal("10")),
                ServiceCost("D", Decimal("5")),
            ),
            period_start="202401",
            period_end="202401",
        )
        filtered = report.filter_by_min_cost(Decimal("15"))
        assert len(filtered.service_costs) == 2
        assert filtered.service_costs[0].service_name == "A"
        assert filtered.service_costs[1].service_name == "B"
        assert filtered.total_cost == Decimal("85")
        assert filtered.period_start == "202401"
        assert filtered.period_end == "202401"

    def test_filter_by_min_cost_empty_result(self) -> None:
        report = CostReport(
            total_cost=Decimal("10"),
            service_costs=(ServiceCost("A", Decimal("5")), ServiceCost("B", Decimal("5"))),
            period_start="202401",
            period_end="202401",
        )
        filtered = report.filter_by_min_cost(Decimal("100"))
        assert len(filtered.service_costs) == 0
        assert filtered.total_cost == Decimal("0")

    def test_filter_by_min_cost_negative_raises(self) -> None:
        report = CostReport(
            total_cost=Decimal("10"),
            service_costs=(ServiceCost("A", Decimal("10")),),
            period_start="202401",
            period_end="202401",
        )
        with pytest.raises(ValueError, match="min_cost cannot be negative"):
            report.filter_by_min_cost(Decimal("-1"))
