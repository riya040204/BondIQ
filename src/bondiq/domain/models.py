
from datetime import date
from decimal import Decimal
from enum import Enum
from typing import Optional

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)


class CouponFrequency(str, Enum):
    ANNUAL = "annual"
    SEMIANNUAL = "semiannual"
    QUARTERLY = "quarterly"
    MONTHLY = "monthly"

    @property
    def payments_per_year(self) -> int:
        return {
            "annual": 1,
            "semiannual": 2,
            "quarterly": 4,
            "monthly": 12,
        }[self.value]


class DayCountConvention(str, Enum):
    ACT_ACT_ISDA = "ACT/ACT_ISDA"
    ACT_360 = "ACT/360"
    ACT_365_FIXED = "ACT/365F"
    THIRTY_360_US = "30/360_US"
    THIRTY_E_360 = "30E/360"


class BondTerms(BaseModel):
    """Validated contractual terms of a fixed-income bond."""

    model_config = ConfigDict(
        extra="forbid",
        validate_assignment=True,
    )

    bond_id: str = Field(min_length=1, max_length=64)
    name: str = Field(min_length=1, max_length=150)

    currency: str = Field(default="INR", min_length=3, max_length=3)

    face_value: Decimal = Field(gt=Decimal("0"))
    coupon_rate_percent: Decimal = Field(
        ge=Decimal("0"),
        le=Decimal("100"),
    )

    issue_date: date
    maturity_date: date

    coupon_frequency: CouponFrequency
    day_count_convention: DayCountConvention

    country_code: Optional[str] = Field(
        default=None,
        min_length=2,
        max_length=2,
    )

    @field_validator("currency", mode="before")
    @classmethod
    def normalize_currency(cls, value):
        if not isinstance(value, str):
            raise ValueError("Currency must be a string.")

        value = value.strip().upper()

        if len(value) != 3 or not value.isalpha():
            raise ValueError("Currency must be a 3-letter code.")

        return value

    @field_validator("country_code", mode="before")
    @classmethod
    def normalize_country_code(cls, value):
        if value is None:
            return None

        if not isinstance(value, str):
            raise ValueError("Country code must be a string.")

        return value.strip().upper()

    @model_validator(mode="after")
    def validate_dates(self):
        if self.issue_date >= self.maturity_date:
            raise ValueError(
                "Issue date must be earlier than maturity date."
            )

        return self
