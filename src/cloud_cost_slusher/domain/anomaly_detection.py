"""Anomaly detection for cost reports."""

from decimal import Decimal

from cloud_cost_slusher.domain.entities import CostAnomaly, CostReport


def detect_anomalies(
    current: CostReport,
    previous: CostReport,
    *,
    min_pct_increase: float = 50.0,
) -> list[CostAnomaly]:
    """Detect services with cost spikes compared to previous period.

    Returns anomalies where current cost increased by at least min_pct_increase
    over the previous period. Services new to current period are included if
    they have non-zero cost. Results are sorted by delta descending.
    """
    previous_by_service = {sc.service_name: sc.cost for sc in previous.service_costs}
    anomalies: list[CostAnomaly] = []

    for sc in current.service_costs:
        prev_cost = previous_by_service.get(sc.service_name, Decimal("0"))
        delta = sc.cost - prev_cost

        if delta <= 0:
            continue

        if prev_cost > 0:
            delta_pct = (delta / prev_cost) * 100
            if delta_pct < min_pct_increase:
                continue
        else:
            delta_pct = Decimal("100") if sc.cost > 0 else Decimal("0")

        anomalies.append(
            CostAnomaly(
                service_name=sc.service_name,
                current_cost=sc.cost,
                previous_cost=prev_cost,
                delta=delta,
                delta_pct=delta_pct,
            )
        )

    anomalies.sort(key=lambda a: a.delta, reverse=True)
    return anomalies
