
from datetime import date
from decimal import Decimal

import pytest

from bondiq.domain.models import (
    BondTerms,
    CouponFrequency,
    DayCountConvention,
)
from bondiq.pricing.bond_pricer import price_bond
from bondiq.pricing.ytm import calculate_ytm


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


def test_ytm_recovers_original_yield():
    bond = make_bond()
    settlement = date(2026, 1, 1)
    original_yield = Decimal("7")

    market_price = price_bond(
        bond,
        settlement,
        original_yield,
    ).clean_price

    calculated_yield = calculate_ytm(
        bond,
        settlement,
        market_price,
    )

    assert abs(calculated_yield - original_yield) < Decimal("0.000001")


def test_ytm_recovers_par_yield():
    bond = make_bond()
    settlement = date(2026, 1, 1)

    result = calculate_ytm(
        bond,
        settlement,
        Decimal("10000"),
    )

    assert abs(result - Decimal("8")) < Decimal("0.000001")


def test_invalid_market_price_rejected():
    with pytest.raises(ValueError):
        calculate_ytm(
            make_bond(),
            date(2026, 1, 1),
            Decimal("0"),
        )


def test_non_decimal_market_price_rejected():
    with pytest.raises(TypeError):
        calculate_ytm(
            make_bond(),
            date(2026, 1, 1),
            10000,
        )
