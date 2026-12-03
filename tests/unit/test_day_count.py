
from datetime import date
from decimal import Decimal

import pytest

from bondiq.domain.models import DayCountConvention
from bondiq.pricing.day_count import year_fraction


def test_actual_360():
    result = year_fraction(
        date(2026, 1, 1),
        date(2026, 7, 1),
        DayCountConvention.ACT_360,
    )
    assert result == Decimal(181) / Decimal(360)


def test_actual_365_fixed():
    result = year_fraction(
        date(2026, 1, 1),
        date(2027, 1, 1),
        DayCountConvention.ACT_365_FIXED,
    )
    assert result == Decimal(365) / Decimal(365)


def test_actual_actual_isda_leap_year():
    result = year_fraction(
        date(2024, 1, 1),
        date(2025, 1, 1),
        DayCountConvention.ACT_ACT_ISDA,
    )
    assert result == Decimal(1)


def test_actual_actual_across_year_boundary():
    result = year_fraction(
        date(2023, 12, 31),
        date(2024, 1, 2),
        DayCountConvention.ACT_ACT_ISDA,
    )

    expected = Decimal(1) / Decimal(365) + Decimal(1) / Decimal(366)

    assert result == expected


def test_thirty_e_360():
    result = year_fraction(
        date(2026, 1, 31),
        date(2026, 2, 28),
        DayCountConvention.THIRTY_E_360,
    )

    assert result == Decimal(28) / Decimal(360)


def test_thirty_360_us_february_end():
    result = year_fraction(
        date(2026, 2, 28),
        date(2026, 3, 31),
        DayCountConvention.THIRTY_360_US,
    )

    assert result == Decimal(30) / Decimal(360)


def test_same_date_returns_zero():
    result = year_fraction(
        date(2026, 1, 1),
        date(2026, 1, 1),
        DayCountConvention.ACT_360,
    )

    assert result == Decimal("0")


def test_negative_period_rejected():
    with pytest.raises(ValueError):
        year_fraction(
            date(2026, 2, 1),
            date(2026, 1, 1),
            DayCountConvention.ACT_360,
        )
