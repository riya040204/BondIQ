
from fastapi.testclient import TestClient

from bondiq.api.main import app

client = TestClient(app)

BOND = {
    "bond_id": "BOND-001",
    "name": "Government Bond",
    "currency": "INR",
    "face_value": "10000",
    "coupon_rate_percent": "8",
    "issue_date": "2026-01-01",
    "maturity_date": "2031-01-01",
    "coupon_frequency": "semiannual",
    "day_count_convention": "ACT/ACT_ISDA",
}


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_pricing_endpoint():
    response = client.post(
        "/api/v1/pricing",
        json={
            "bond": BOND,
            "settlement_date": "2026-01-01",
            "annual_yield_percent": "8",
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["clean_price"] == 10000
    assert data["dirty_price"] == 10000


def test_ytm_endpoint():
    response = client.post(
        "/api/v1/ytm",
        json={
            "bond": BOND,
            "settlement_date": "2026-01-01",
            "market_clean_price": "10000",
        },
    )

    assert response.status_code == 200
    assert abs(
        response.json()["yield_to_maturity_percent"] - 8
    ) < 0.000001


def test_risk_endpoint():
    response = client.post(
        "/api/v1/risk",
        json={
            "bond": BOND,
            "settlement_date": "2026-01-01",
            "annual_yield_percent": "8",
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["macaulay_duration"] > 0
    assert data["modified_duration"] > 0
    assert data["dv01"] > 0
    assert data["convexity"] > 0
