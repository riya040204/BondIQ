
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, localcontext

from bondiq.domain.models import BondTerms
from bondiq.pricing.bond_pricer import price_bond
from bondiq.pricing.cashflows import generate_cash_flows


@dataclass(frozen=True)
class BondRiskMetrics:
    macaulay_duration: Decimal
    modified_duration: Decimal
    dv01: Decimal
    convexity: Decimal


def calculate_risk_metrics(
    bond: BondTerms,
    settlement_date: date,
    annual_yield_percent: Decimal,
) -> BondRiskMetrics:

    if not isinstance(annual_yield_percent, Decimal):
        raise TypeError("Yield must be a Decimal.")

    if annual_yield_percent <= Decimal("-100") * (
        Decimal(bond.coupon_frequency.payments_per_year)
    ):
        raise ValueError("Yield is outside the valid discounting range.")

    with localcontext() as context:
        context.prec = 34

        frequency = Decimal(
            bond.coupon_frequency.payments_per_year
        )

        periodic_yield = annual_yield_percent / Decimal("100") / frequency

        if periodic_yield <= Decimal("-1"):
            raise ValueError("Invalid periodic yield.")

        base_price = price_bond(
            bond, settlement_date, annual_yield_percent
        )

        dirty_price = base_price.dirty_price

        if dirty_price <= 0:
            raise ValueError("Bond dirty price must be positive.")

        cashflows = generate_cash_flows(bond)

        # Find the next coupon date after settlement.
        future_flows = [
            flow for flow in cashflows
            if flow.payment_date > settlement_date
        ]

        if not future_flows:
            raise ValueError("No future cash flows.")

        previous_coupon = bond.issue_date
        next_coupon = future_flows[0].payment_date

        for flow in cashflows:
            if flow.payment_date <= settlement_date:
                previous_coupon = flow.payment_date

        full_period_fraction = Decimal(
            (next_coupon - previous_coupon).days
        )
        elapsed_fraction = Decimal(
            (settlement_date - previous_coupon).days
        )

        if full_period_fraction <= 0:
            raise ValueError("Invalid coupon period.")

        elapsed_periods = elapsed_fraction / full_period_fraction

        macaulay_numerator = Decimal("0")
        convexity_numerator = Decimal("0")

        for flow in future_flows:
            # Period count from settlement, adjusted for accrued period.
            payment_period = (
                Decimal(future_flows.index(flow) + 1)
                - elapsed_periods
            )

            discount_factor = (
                Decimal("1") + periodic_yield
            ) ** (-payment_period)

            present_value = flow.total_amount * discount_factor

            macaulay_numerator += payment_period * present_value

            convexity_numerator += (
                payment_period
                * (payment_period + Decimal("1"))
                * present_value
                / ((Decimal("1") + periodic_yield) ** Decimal("2"))
            )

        macaulay_periods = macaulay_numerator / dirty_price
        macaulay_duration = macaulay_periods / frequency

        modified_duration = macaulay_duration / (
            Decimal("1") + periodic_yield
        )

        # DV01: price change for a 1 basis-point annual yield move.
        dv01 = (
            dirty_price
            * modified_duration
            * Decimal("0.0001")
        )

        convexity = (
            convexity_numerator
            / (dirty_price * frequency * frequency)
        )

        return BondRiskMetrics(
            macaulay_duration=macaulay_duration,
            modified_duration=modified_duration,
            dv01=dv01,
            convexity=convexity,
        )
