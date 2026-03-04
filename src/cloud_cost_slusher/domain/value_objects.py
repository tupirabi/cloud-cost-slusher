"""Value objects for the domain."""

from dataclasses import dataclass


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
