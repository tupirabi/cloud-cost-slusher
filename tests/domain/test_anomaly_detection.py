"""Tests for anomaly detection."""

from decimal import Decimal

from cloud_cost_slusher.domain import CostReport, ServiceCost, detect_anomalies


class TestDetectAnomalies:
    def test_detects_spike_above_threshold(self) -> None:
        previous = CostReport(
            total_cost=Decimal("100"),
            service_costs=(
                ServiceCost("Compute Engine", Decimal("80")),
                ServiceCost("Cloud Storage", Decimal("20")),
            ),
            period_start="202401",
            period_end="202401",
        )
        current = CostReport(
            total_cost=Decimal("200"),
            service_costs=(
                ServiceCost("Compute Engine", Decimal("160")),  # 100% increase
                ServiceCost("Cloud Storage", Decimal("40")),  # 100% increase
            ),
            period_start="202402",
            period_end="202402",
        )

        result = detect_anomalies(current, previous, min_pct_increase=50.0)

        assert len(result) == 2
        assert result[0].service_name == "Compute Engine"
        assert result[0].delta == Decimal("80")
        assert result[0].delta_pct == Decimal("100")
        assert result[1].service_name == "Cloud Storage"
        assert result[1].delta == Decimal("20")

    def test_excludes_below_threshold(self) -> None:
        previous = CostReport(
            total_cost=Decimal("100"),
            service_costs=(ServiceCost("Compute Engine", Decimal("100")),),
            period_start="202401",
            period_end="202401",
        )
        current = CostReport(
            total_cost=Decimal("120"),
            service_costs=(ServiceCost("Compute Engine", Decimal("120")),),  # 20%
            period_start="202402",
            period_end="202402",
        )

        result = detect_anomalies(current, previous, min_pct_increase=50.0)

        assert len(result) == 0

    def test_includes_new_services(self) -> None:
        previous = CostReport(
            total_cost=Decimal("50"),
            service_costs=(ServiceCost("Compute Engine", Decimal("50")),),
            period_start="202401",
            period_end="202401",
        )
        current = CostReport(
            total_cost=Decimal("150"),
            service_costs=(
                ServiceCost("Compute Engine", Decimal("50")),
                ServiceCost("BigQuery", Decimal("100")),  # new service
            ),
            period_start="202402",
            period_end="202402",
        )

        result = detect_anomalies(current, previous, min_pct_increase=50.0)

        assert len(result) == 1
        assert result[0].service_name == "BigQuery"
        assert result[0].previous_cost == Decimal("0")
        assert result[0].delta_pct == Decimal("100")

    def test_sorted_by_delta_descending(self) -> None:
        previous = CostReport(
            total_cost=Decimal("100"),
            service_costs=(
                ServiceCost("A", Decimal("10")),
                ServiceCost("B", Decimal("20")),
                ServiceCost("C", Decimal("30")),
            ),
            period_start="202401",
            period_end="202401",
        )
        current = CostReport(
            total_cost=Decimal("250"),
            service_costs=(
                ServiceCost("A", Decimal("60")),  # +50, 500%
                ServiceCost("B", Decimal("80")),  # +60, 300%
                ServiceCost("C", Decimal("110")),  # +80, 267%
            ),
            period_start="202402",
            period_end="202402",
        )

        result = detect_anomalies(current, previous, min_pct_increase=50.0)

        assert len(result) == 3
        assert result[0].service_name == "C"  # delta 80
        assert result[1].service_name == "B"  # delta 60
        assert result[2].service_name == "A"  # delta 50
