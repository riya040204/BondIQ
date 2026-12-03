
from datetime import date
from decimal import Decimal

from bondiq.domain.models import (
    BondTerms,
    CouponFrequency,
    DayCountConvention,
)
from bondiq.pricing.cashflows import generate_cash_flows


def make_test_bond():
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


def test_semiannual_cash_flow_schedule():
    bond = make_test_bond()

    flows = generate_cash_flows(bond)

    assert len(flows) == 10

    assert flows[0].payment_date == date(2026, 7, 1)
    assert flows[-1].payment_date == date(2031, 1, 1)


def test_coupon_amount():
    flows = generate_cash_flows(make_test_bond())

    assert flows[0].coupon_amount == Decimal("400")


def test_principal_repayment_at_maturity():
    flows = generate_cash_flows(make_test_bond())

    assert flows[-1].principal_amount == Decimal("10000")

    assert sum(
        (flow.principal_amount for flow in flows),
        Decimal("0"),
    ) == Decimal("10000")


def test_total_cash_flow():
    flows = generate_cash_flows(make_test_bond())

    assert flows[-1].total_amount == Decimal("10400")
