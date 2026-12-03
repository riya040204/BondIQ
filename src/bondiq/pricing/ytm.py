
from decimal import Decimal, localcontext

from bondiq.domain.models import BondTerms
from bondiq.pricing.bond_pricer import price_bond


def calculate_ytm(
    bond: BondTerms,
    settlement_date,
    market_clean_price: Decimal,
    tolerance: Decimal = Decimal("0.00000001"),
    max_iterations: int = 200,
) -> Decimal:
    """
    Calculate annual nominal yield to maturity using
    bisection on the clean-price valuation function.

    Returns yield as a percentage, e.g. Decimal("7.25").
    """

    if not isinstance(market_clean_price, Decimal):
        raise TypeError("Market price must be supplied as Decimal.")

    if market_clean_price <= 0:
        raise ValueError("Market price must be positive.")

    if tolerance <= 0 or max_iterations <= 0:
        raise ValueError("Tolerance and iterations must be positive.")

    frequency = bond.coupon_frequency.payments_per_year

    with localcontext() as context:
        context.prec = 34

        # Periodic discount rate must remain greater than -100%.
        lower = Decimal("-100") * Decimal(frequency) + Decimal("0.000001")
        upper = Decimal("100")

        def price_difference(yield_percent: Decimal) -> Decimal:
            result = price_bond(
                bond,
                settlement_date,
                yield_percent,
            )
            return result.clean_price - market_clean_price

        low_value = price_difference(lower)
        high_value = price_difference(upper)

        # Expand upper bound if the root is outside the initial range.
        while low_value * high_value > 0 and upper < Decimal("100000"):
            upper *= Decimal("2")
            high_value = price_difference(upper)

        if low_value * high_value > 0:
            raise ValueError("Could not bracket a valid YTM solution.")

        for _ in range(max_iterations):
            midpoint = (lower + upper) / Decimal("2")
            mid_value = price_difference(midpoint)

            if abs(mid_value) <= tolerance:
                return midpoint

            if low_value * mid_value > 0:
                lower = midpoint
                low_value = mid_value
            else:
                upper = midpoint
                high_value = mid_value

        raise ArithmeticError(
            "YTM calculation did not converge within the iteration limit."
        )
