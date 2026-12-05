
from datetime import date
from decimal import Decimal

from bondiq.domain.models import (
    BondTerms,
    CouponFrequency,
    DayCountConvention,
)
from bondiq.risk.duration import calculate_risk_metrics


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


def test_risk_metrics_are_positive():
    metrics = calculate_risk_metrics(
        make_bond(), date(2026, 1, 1), Decimal("8")
    )

    assert metrics.macaulay_duration > 0
    assert metrics.modified_duration > 0
    assert metrics.dv01 > 0
    assert metrics.convexity > 0


def test_modified_duration_less_than_macaulay():
    metrics = calculate_risk_metrics(
        make_bond(), date(2026, 1, 1), Decimal("8")
    )

    assert metrics.modified_duration < metrics.macaulay_duration


def test_shorter_maturity_has_lower_duration():
    bond = make_bond()

    long_metrics = calculate_risk_metrics(
        bond, date(2026, 1, 1), Decimal("8")
    )

    short_bond = bond.model_copy(
        update={"maturity_date": date(2028, 1, 1)}
    )

    short_metrics = calculate_risk_metrics(
        short_bond, date(2026, 1, 1), Decimal("8")
    )

    assert short_metrics.macaulay_duration < long_metrics.macaulay_duration
