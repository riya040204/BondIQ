
from datetime import date
from decimal import Decimal

import pytest

from bondiq.domain.models import (
    BondTerms,
    CouponFrequency,
    DayCountConvention,
)
from bondiq.pricing.bond_pricer import price_bond


def make_bond():
    return BondTerms(
        bond_id="BOND-001",
        name="Government Bond",
        currency="INR",
        face_value=Decimal("10000"),
        coupon_rate_percent=Decimal("8"),
        issue_date=date(2026, 1, 1),
        maturity_date=date(2031, 1, 1),
        coupon_frequency=CouponFrequency.SEMIANNUAL,
        day_count_convention=DayCountConvention.ACT_ACT_ISDA,
    )


def test_bond_trades_at_premium():
    result = price_bond(
        make_bond(),
        date(2026, 1, 1),
        Decimal("7"),
    )

    assert result.clean_price > Decimal("10000")


def test_bond_trades_at_discount():
    result = price_bond(
        make_bond(),
        date(2026, 1, 1),
        Decimal("9"),
    )

    assert result.clean_price < Decimal("10000")


def test_coupon_equals_yield_at_par():
    result = price_bond(
        make_bond(),
        date(2026, 1, 1),
        Decimal("8"),
    )

    assert abs(
        result.clean_price - Decimal("10000")
    ) < Decimal("0.000001")


def test_dirty_price_equals_clean_plus_accrued():
    result = price_bond(
        make_bond(),
        date(2026, 4, 1),
        Decimal("7"),
    )

    assert abs(
        result.dirty_price
        - result.clean_price
        - result.accrued_interest
    ) < Decimal("0.000001")


def test_accrued_interest_is_zero_on_coupon_date():
    result = price_bond(
        make_bond(),
        date(2026, 7, 1),
        Decimal("7"),
    )

    assert result.accrued_interest == Decimal("0")


def test_settlement_after_maturity_rejected():
    with pytest.raises(ValueError):
        price_bond(
            make_bond(),
            date(2031, 1, 2),
            Decimal("7"),
        )


def test_invalid_discount_base_rejected():
    with pytest.raises(ValueError):
        price_bond(
            make_bond(),
            date(2026, 1, 1),
            Decimal("-200"),
        )
