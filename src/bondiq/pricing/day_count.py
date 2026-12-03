
from datetime import date
from decimal import Decimal

from bondiq.domain.models import DayCountConvention


def is_leap_year(year: int) -> bool:
    return year % 4 == 0 and (
        year % 100 != 0 or year % 400 == 0
    )


def actual_actual_isda(start: date, end: date) -> Decimal:
    """Calculate Actual/Actual ISDA year fraction."""

    total = Decimal("0")
    current = start

    while current < end:
        next_year = date(current.year + 1, 1, 1)
        segment_end = min(end, next_year)

        days = (segment_end - current).days
        denominator = Decimal(
            "366" if is_leap_year(current.year) else "365"
        )

        total += Decimal(days) / denominator
        current = segment_end

    return total


def actual_360(start: date, end: date) -> Decimal:
    return Decimal((end - start).days) / Decimal("360")


def actual_365_fixed(start: date, end: date) -> Decimal:
    return Decimal((end - start).days) / Decimal("365")


def thirty_360_us(start: date, end: date) -> Decimal:
    """30/360 US convention, including February month-end rules."""

    d1 = start.day
    d2 = end.day

    start_feb_end = (
        start.month == 2
        and start.day == (
            date(start.year, 3, 1) - date(start.year, 2, 1)
        ).days
    )

    end_feb_end = (
        end.month == 2
        and end.day == (
            date(end.year, 3, 1) - date(end.year, 2, 1)
        ).days
    )

    if start_feb_end:
        d1 = 30
        if end_feb_end:
            d2 = 30

    if d1 == 31:
        d1 = 30

    if d2 == 31 and d1 == 30:
        d2 = 30

    days = (
        (end.year - start.year) * 360
        + (end.month - start.month) * 30
        + (d2 - d1)
    )

    return Decimal(days) / Decimal("360")


def thirty_e_360(start: date, end: date) -> Decimal:
    """30E/360 European convention."""

    d1 = min(start.day, 30)
    d2 = min(end.day, 30)

    days = (
        (end.year - start.year) * 360
        + (end.month - start.month) * 30
        + (d2 - d1)
    )

    return Decimal(days) / Decimal("360")


def year_fraction(
    start: date,
    end: date,
    convention: DayCountConvention,
) -> Decimal:
    """Calculate year fraction using the selected convention."""

    if start > end:
        raise ValueError("Start date cannot be after end date.")

    if start == end:
        return Decimal("0")

    calculators = {
        DayCountConvention.ACT_ACT_ISDA: actual_actual_isda,
        DayCountConvention.ACT_360: actual_360,
        DayCountConvention.ACT_365_FIXED: actual_365_fixed,
        DayCountConvention.THIRTY_360_US: thirty_360_us,
        DayCountConvention.THIRTY_E_360: thirty_e_360,
    }

    return calculators[convention](start, end)
