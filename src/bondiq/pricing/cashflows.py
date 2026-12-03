
import calendar
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from bondiq.domain.models import BondTerms


MONTHS_PER_YEAR = 12


@dataclass(frozen=True)
class CashFlow:
    payment_date: date
    coupon_amount: Decimal
    principal_amount: Decimal

    @property
    def total_amount(self) -> Decimal:
        return self.coupon_amount + self.principal_amount


def subtract_months(anchor: date, months: int) -> date:
    """Calculate a date relative to the original maturity anchor."""

    month_index = anchor.year * 12 + anchor.month - 1 - months

    year = month_index // 12
    month = month_index % 12 + 1

    last_day = calendar.monthrange(year, month)[1]
    day = min(anchor.day, last_day)

    return date(year, month, day)


def generate_cash_flows(bond: BondTerms) -> list[CashFlow]:
    """
    Generate regular coupon cash flows and principal repayment.

    Schedule is anchored to maturity and generated backwards.
    Irregular first/last stub periods and business-day
    adjustments are not supported in this initial version.
    """

    payments_per_year = (
        bond.coupon_frequency.payments_per_year
    )

    months_per_period = MONTHS_PER_YEAR // payments_per_year

    annual_coupon_rate = (
        bond.coupon_rate_percent / Decimal("100")
    )

    coupon_per_period = (
        bond.face_value
        * annual_coupon_rate
        / Decimal(payments_per_year)
    )

    payment_dates = []
    period = 0

    while True:
        payment_date = subtract_months(
            bond.maturity_date,
            period * months_per_period,
        )

        if payment_date <= bond.issue_date:
            break

        payment_dates.append(payment_date)
        period += 1

    payment_dates.reverse()

    cash_flows = []

    for payment_date in payment_dates:
        is_maturity = payment_date == bond.maturity_date

        principal = (
            bond.face_value
            if is_maturity
            else Decimal("0")
        )

        cash_flows.append(
            CashFlow(
                payment_date=payment_date,
                coupon_amount=coupon_per_period,
                principal_amount=principal,
            )
        )

    return cash_flows
