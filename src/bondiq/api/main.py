
from datetime import date
from decimal import Decimal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from bondiq.domain.models import BondTerms
from bondiq.pricing.bond_pricer import price_bond
from bondiq.pricing.ytm import calculate_ytm
from bondiq.risk.duration import calculate_risk_metrics


app = FastAPI(
    title="BondIQ API",
    description="Enterprise Fixed-Income Pricing and Analytics Platform",
    version="0.2.0",
)


# -------------------------
# Request models
# -------------------------

class PricingRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    bond: BondTerms
    settlement_date: date
    annual_yield_percent: Decimal


class YTMRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    bond: BondTerms
    settlement_date: date
    market_clean_price: Decimal = Field(gt=0)


class RiskRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    bond: BondTerms
    settlement_date: date
    annual_yield_percent: Decimal


# -------------------------
# General endpoints
# -------------------------

@app.get("/")
async def root():
    return {
        "application": "BondIQ",
        "message": "Fixed-Income Intelligence Platform",
        "version": "0.2.0",
        "status": "operational",
    }


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "service": "bondiq-api",
    }


# -------------------------
# Bond pricing endpoint
# -------------------------

@app.post("/api/v1/pricing")
async def calculate_bond_price(request: PricingRequest):

    try:
        result = price_bond(
            request.bond,
            request.settlement_date,
            request.annual_yield_percent,
        )

        return {
            "bond_id": result.bond_id,
            "settlement_date": result.settlement_date,
            "annual_yield_percent": result.annual_yield_percent,
            "accrued_interest": result.accrued_interest,
            "dirty_price": result.dirty_price,
            "clean_price": result.clean_price,
        }

    except (ValueError, TypeError) as exc:
        raise HTTPException(status_code=422, detail=str(exc))


# -------------------------
# Yield to maturity endpoint
# -------------------------

@app.post("/api/v1/ytm")
async def calculate_bond_ytm(request: YTMRequest):

    try:
        yield_percent = calculate_ytm(
            request.bond,
            request.settlement_date,
            request.market_clean_price,
        )

        return {
            "bond_id": request.bond.bond_id,
            "market_clean_price": request.market_clean_price,
            "yield_to_maturity_percent": yield_percent,
        }

    except (ValueError, TypeError, ArithmeticError) as exc:
        raise HTTPException(status_code=422, detail=str(exc))


# -------------------------
# Risk analytics endpoint
# -------------------------

@app.post("/api/v1/risk")
async def calculate_bond_risk(request: RiskRequest):

    try:
        metrics = calculate_risk_metrics(
            request.bond,
            request.settlement_date,
            request.annual_yield_percent,
        )

        return {
            "bond_id": request.bond.bond_id,
            "macaulay_duration": metrics.macaulay_duration,
            "modified_duration": metrics.modified_duration,
            "dv01": metrics.dv01,
            "convexity": metrics.convexity,
        }

    except (ValueError, TypeError, ArithmeticError) as exc:
        raise HTTPException(status_code=422, detail=str(exc))
