"""Tests for domain value objects."""

import pytest

from cloud_cost_slusher.domain import DateRange


class TestDateRange:
    def test_valid_creation(self) -> None:
        dr = DateRange(start="202401", end="202403")
        assert dr.start == "202401"
        assert dr.end == "202403"

    def test_invalid_start_format_raises(self) -> None:
        with pytest.raises(ValueError, match="start must be YYYYMM"):
            DateRange(start="2024-01", end="202403")

    def test_invalid_end_format_raises(self) -> None:
        with pytest.raises(ValueError, match="end must be YYYYMM"):
            DateRange(start="202401", end="24-03")

    def test_start_after_end_raises(self) -> None:
        with pytest.raises(ValueError, match="start must be <= end"):
            DateRange(start="202403", end="202401")
