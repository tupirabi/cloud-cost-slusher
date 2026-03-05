"""Value objects for the domain."""

from dataclasses import dataclass
from datetime import datetime, timezone


@dataclass(frozen=True)
class DateRange:
    """Date range in YYYYMM format for billing queries."""

    start: str  # YYYYMM
    end: str  # YYYYMM

    def __post_init__(self) -> None:
        if len(self.start) != 6 or not self.start.isdigit():
            raise ValueError("start must be YYYYMM format")
        if len(self.end) != 6 or not self.end.isdigit():
            raise ValueError("end must be YYYYMM format")
        if self.start > self.end:
            raise ValueError("start must be <= end")

    @classmethod
    def from_period_string(cls, period: str) -> "DateRange":
        """Parse period string (YYYYMM, YYYYMM-YYYYMM, or 7d/30d) into DateRange."""
        if period.endswith("d"):
            now = datetime.now(timezone.utc)
            end_month = f"{now.year}{now.month:02d}"
            if int(period[:-1]) <= 31:
                start_month = end_month
            else:
                if now.month == 1:
                    start_month = f"{now.year - 1}12"
                else:
                    start_month = f"{now.year}{now.month - 1:02d}"
            return cls(start=start_month, end=end_month)
        if "-" in period:
            start, end = period.split("-", 1)
            return cls(start=start.strip(), end=end.strip())
        return cls(start=period, end=period)
