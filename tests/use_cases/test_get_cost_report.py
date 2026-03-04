"""Tests for GetCostReportUseCase."""

from __future__ import annotations

from cloud_cost_slusher.adapters.in_memory_cost_repository import InMemoryCostRepository
from cloud_cost_slusher.domain import DateRange
from cloud_cost_slusher.use_cases import GetCostReportUseCase


class TestGetCostReportUseCase:
    def test_execute_returns_report_from_repository(
        self, sample_cost_report, sample_date_range: DateRange
    ) -> None:
        repo = InMemoryCostRepository(report=sample_cost_report)
        use_case = GetCostReportUseCase(cost_repository=repo)

        result = use_case.execute(sample_date_range)

        assert result == sample_cost_report
