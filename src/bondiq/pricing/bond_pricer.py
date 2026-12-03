
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, localcontext

from bondiq.domain.models import BondTerms
from bondiq.pricing.cashflows import generate_cash_flows
from bondiq.pricing.day_count import year_fraction


@dataclass(frozen=True)
class BondPriceResult:
    bond_id: str
    settlement_date: date
    annual_yield_percent: Decimal
    accrued_interest: Decimal
    dirty_price: Decimal
    clean_price: Decimal


def price_bond(
    bond: BondTerms,
    settlement_date: date,
    annual_yield_percent: Decimal,
) -> BondPriceResult:
    """
    Calculate a regular fixed-rate bond's dirty and clean prices.

    Yield is an annual nominal percentage compounded at
    the bond's coupon frequency.

    Initial scope:
    - Regular coupon periods
    - Settlement between issue and maturity
    - No ex-coupon rules
    - No irregular stub periods
    """

    if not bond.issue_date <= settlement_date < bond.maturity_date:
        raise ValueError(
            "Settlement date must be on or after issue date "
            "and before maturity date."
        )

    if not isinstance(annual_yield_percent, Decimal):
        raise TypeError("Yield must be supplied as Decimal.")

    frequency = bond.coupon_frequency.payments_per_year

    yield_rate = (
        annual_yield_percent / Decimal("100")
    )

    periodic_rate = yield_rate / Decimal(frequency)

    if periodic_rate <= Decimal("-1"):
        raise ValueError(
            "Yield produces a non-positive discount base."
        )

    flows = generate_cash_flows(bond)

    payment_dates = [
        flow.payment_date for flow in flows
    ]

    previous_coupon_date = bond.issue_date

    for payment_date in payment_dates:
        if payment_date <= settlement_date:
            previous_coupon_date = payment_date
        else:
            break

    future_flows = [
        flow for flow in flows
        if flow.payment_date > settlement_date
    ]

    if not future_flows:
        raise ValueError("No future cash flows available.")

    next_coupon_date = future_flows[0].payment_date

    full_period_fraction = year_fraction(
        previous_coupon_date,
        next_coupon_date,
        bond.day_count_convention,
    )

    elapsed_fraction = year_fraction(
        previous_coupon_date,
        settlement_date,
        bond.day_count_convention,
    )

    if full_period_fraction <= Decimal("0"):
        raise ValueError("Invalid coupon period.")

    accrued_period_fraction = (
        elapsed_fraction / full_period_fraction
    )

    accrued_interest = (
        future_flows[0].coupon_amount
        * accrued_period_fraction
    )

    dirty_price = Decimal("0")

    with localcontext() as context:
        context.prec = 34

        for index, flow in enumerate(future_flows):
            exponent = (
                Decimal(index + 1)
                - accrued_period_fraction
            )

            discount_factor = (
                Decimal("1") + periodic_rate
            ) ** (-exponent)

            dirty_price += (
                flow.total_amount * discount_factor
            )

    clean_price = dirty_price - accrued_interest

    return BondPriceResult(
        bond_id=bond.bond_id,
        settlement_date=settlement_date,
        annual_yield_percent=annual_yield_percent,
        accrued_interest=accrued_interest,
        dirty_price=dirty_price,
        clean_price=clean_price,
    )
