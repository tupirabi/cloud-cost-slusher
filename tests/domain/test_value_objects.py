"""Tests for domain value objects."""

from unittest.mock import MagicMock, patch

import pytest

from cloud_cost_slusher.domain import DateRange


class TestDateRangeFromPeriodString:
    def test_single_month(self) -> None:
        result = DateRange.from_period_string("202403")
        assert result == DateRange(start="202403", end="202403")

    def test_month_range(self) -> None:
        result = DateRange.from_period_string("202401-202403")
        assert result == DateRange(start="202401", end="202403")

    @patch("cloud_cost_slusher.domain.value_objects.datetime")
    def test_7d_uses_current_month(self, mock_dt: object) -> None:
        mock_now = MagicMock()
        mock_now.year = 2024
        mock_now.month = 3
        mock_dt.now.return_value = mock_now

        result = DateRange.from_period_string("7d")
        assert result.start == "202403"
        assert result.end == "202403"

    @patch("cloud_cost_slusher.domain.value_objects.datetime")
    def test_60d_spans_two_months(self, mock_dt: object) -> None:
        mock_now = MagicMock()
        mock_now.year = 2024
        mock_now.month = 3
        mock_dt.now.return_value = mock_now

        result = DateRange.from_period_string("60d")
        assert result.start == "202402"
        assert result.end == "202403"

    @patch("cloud_cost_slusher.domain.value_objects.datetime")
    def test_60d_january_spans_dec_prev_year(self, mock_dt: object) -> None:
        mock_now = MagicMock()
        mock_now.year = 2024
        mock_now.month = 1
        mock_dt.now.return_value = mock_now

        result = DateRange.from_period_string("60d")
        assert result.start == "202312"
        assert result.end == "202401"

    def test_empty_period_raises(self) -> None:
        with pytest.raises(ValueError, match="period cannot be empty"):
            DateRange.from_period_string("")
        with pytest.raises(ValueError, match="period cannot be empty"):
            DateRange.from_period_string("   ")

    def test_invalid_nd_format_raises(self) -> None:
        with pytest.raises(ValueError, match="Nd where N is digits"):
            DateRange.from_period_string("7xd")
        with pytest.raises(ValueError, match="Nd where N is digits"):
            DateRange.from_period_string("abcd")

    def test_incomplete_range_raises(self) -> None:
        with pytest.raises(ValueError, match="start and end"):
            DateRange.from_period_string("202401-")
        with pytest.raises(ValueError, match="start and end"):
            DateRange.from_period_string("-202403")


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
