
from datetime import date
from decimal import Decimal

from bondiq.domain.models import (
    BondTerms,
    CouponFrequency,
    DayCountConvention,
)
from bondiq.pricing.bond_pricer import price_bond
from bondiq.risk.duration import calculate_risk_metrics


def test_dv01_against_finite_difference():
    bond = BondTerms(
        bond_id="BENCH-001",
        name="Benchmark Bond",
        currency="INR",
        face_value=Decimal("10000"),
        coupon_rate_percent=Decimal("8"),
        issue_date=date(2026, 1, 1),
        maturity_date=date(2031, 1, 1),
        coupon_frequency=CouponFrequency.SEMIANNUAL,
        day_count_convention=DayCountConvention.ACT_ACT_ISDA,
    )

    settlement = date(2026, 1, 1)
    yield_rate = Decimal("8")
    bump = Decimal("0.01")  # 1 basis point in percentage points

    metrics = calculate_risk_metrics(
        bond, settlement, yield_rate
    )

    price_down = price_bond(
        bond, settlement, yield_rate - bump
    ).clean_price

    price_up = price_bond(
        bond, settlement, yield_rate + bump
    ).clean_price

    numerical_dv01 = (price_down - price_up) / Decimal("2")

    difference = abs(metrics.dv01 - numerical_dv01)

    assert difference < Decimal("0.0001"), (
        f"DV01 mismatch: engine={metrics.dv01}, "
        f"finite_difference={numerical_dv01}"
    )

def test_convexity_against_finite_difference():
    bond = BondTerms(
        bond_id="BENCH-002",
        name="Benchmark Bond",
        currency="INR",
        face_value=Decimal("10000"),
        coupon_rate_percent=Decimal("8"),
        issue_date=date(2026, 1, 1),
        maturity_date=date(2031, 1, 1),
        coupon_frequency=CouponFrequency.SEMIANNUAL,
        day_count_convention=DayCountConvention.ACT_ACT_ISDA,
    )

    settlement = date(2026, 1, 1)
    yield_rate = Decimal("8")
    bump = Decimal("0.01")

    metrics = calculate_risk_metrics(
        bond, settlement, yield_rate
    )

    base_price = price_bond(
        bond, settlement, yield_rate
    ).clean_price

    price_down = price_bond(
        bond, settlement, yield_rate - bump
    ).clean_price

    price_up = price_bond(
        bond, settlement, yield_rate + bump
    ).clean_price

    delta_y = bump / Decimal("100")

    numerical_convexity = (
        price_down + price_up - Decimal("2") * base_price
    ) / (base_price * delta_y * delta_y)

    difference = abs(metrics.convexity - numerical_convexity)

    assert difference < Decimal("0.001"), (
        f"Convexity mismatch: engine={metrics.convexity}, "
        f"finite_difference={numerical_convexity}"
    )

