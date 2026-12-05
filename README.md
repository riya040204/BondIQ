# BondIQ — Fixed-Income Pricing & Risk Analytics Engine

BondIQ is a deterministic fixed-income pricing and analytics engine built with Python, Decimal arithmetic, FastAPI and Docker.

It calculates bond cash flows, accrued interest, clean and dirty prices, yield to maturity, and interest-rate risk metrics.

## Core Features

- Bond cash-flow schedule generation
- Day-count conventions:
  - Actual/Actual ISDA
  - Actual/360
  - Actual/365 Fixed
  - 30/360 US
  - 30E/360
- Clean price, dirty price and accrued interest
- Yield to Maturity using bisection root finding
- Macaulay Duration
- Modified Duration
- DV01
- Convexity
- REST API with interactive Swagger documentation
- Docker-based deployment
- Automated unit and integration tests

## Technology Stack

- Python 3.13
- FastAPI
- Pydantic
- Decimal arithmetic
- Pytest
- HTTPX
- Docker and Docker Compose

## Project Structure

```text
BondIQ/
├── src/
│   └── bondiq/
│       ├── api/
│       │   └── main.py
│       ├── domain/
│       │   └── models.py
│       ├── pricing/
│       │   ├── cashflows.py
│       │   ├── day_count.py
│       │   ├── bond_pricer.py
│       │   └── ytm.py
│       └── risk/
│           └── duration.py
├── tests/
│   ├── unit/
│   └── integration/
├── docs/
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
└── .gitignore
```

## Quick Start — Docker

Prerequisites:

- Docker Desktop with Docker Compose

Build and start the application:

```bash
docker compose up --build -d
```

Check container status:

```bash
docker compose ps
```

View logs:

```bash
docker compose logs -f
```

Open the API documentation:

http://localhost:8000/docs

Health check:

http://localhost:8000/health

Stop the application:

```bash
docker compose down
```

## Local Development

Create and activate a virtual environment, then install dependencies:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Set the Python source path:

```powershell
$env:PYTHONPATH = "$PWD\src"
```

Start the API:

```bash
python -m uvicorn bondiq.api.main:app --reload --app-dir src
```

## API Endpoints

| Method | Endpoint          | Description             |
| ------ | ----------------- | ----------------------- |
| GET    | `/`               | Application information |
| GET    | `/health`         | Health status           |
| POST   | `/api/v1/pricing` | Bond pricing            |
| POST   | `/api/v1/ytm`     | Yield to maturity       |
| POST   | `/api/v1/risk`    | Risk analytics          |

All POST endpoints accept JSON request bodies. See `/docs` for request schemas and interactive testing.

## Running Tests

Run the complete test suite:

```powershell
$env:PYTHONPATH = "$PWD\src"
python -m pytest tests -v
```

The test suite covers:

- Cash-flow generation
- Day-count calculations
- Bond pricing
- Yield to maturity
- Risk analytics
- API integration
- Finite-difference DV01 and convexity benchmarks

## Numerical Methodology

Bond pricing uses Decimal arithmetic with elevated precision.

Yield to Maturity is solved using a bracketed bisection method.

DV01 and convexity are additionally checked against finite-difference repricing benchmarks.

## Current Scope and Limitations

The current engine focuses on regular coupon schedules and supported day-count conventions.

Business-day adjustments, holiday calendars, irregular stub periods, ex-coupon treatment, and external live market-data integrations are not yet implemented.

Risk calculations should be validated against instrument-specific market conventions before production use.

## License

Developed as an engineering challenge project.
