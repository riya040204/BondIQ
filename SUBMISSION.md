# BondIQ — High-Precision Bond Pricing Engine

## 1. Overview

BondIQ is a deterministic fixed-income pricing and analytics engine designed to calculate bond cash flows, accrued interest, clean and dirty prices, yield to maturity (YTM), and interest-rate risk metrics. The system exposes its calculations through a REST API and supports containerized execution.

## 2. Architecture and Engineering

The application follows a modular Python architecture:

- **Domain:** Validated bond terms, coupon frequencies and day-count conventions using Pydantic.
- **Pricing:** Cash-flow generation, day-count calculations, clean and dirty bond pricing.
- **YTM:** Bracketed bisection root-finding method.
- **Risk:** Macaulay Duration, Modified Duration, DV01 and Convexity.
- **API:** FastAPI endpoints for pricing, YTM and risk calculations.

Financial calculations use Python Decimal arithmetic with elevated precision to reduce binary floating-point representation errors. Dependencies are pinned in requirements.txt, and Docker provides a reproducible application environment.

## 3. Correctness and Validation

The automated test suite covers cash-flow schedules, coupon and principal payments, day-count conventions, bond pricing, accrued interest, YTM, risk metrics and REST API integration.

Additional finite-difference benchmark tests compare calculated DV01 and Convexity against numerical repricing under small yield changes.

The current development test run has passed 32 tests.

## 4. Performance and Execution

The API is served using Uvicorn and FastAPI. Docker Compose builds and runs the application on port 8000, with a health check against `/health`.

The implementation uses deterministic calculations and avoids unnecessary external services in the core pricing path.

Performance benchmarking under large-scale workloads remains future work.

## 5. Current Limitations

The current implementation supports regular coupon schedules. Irregular stub periods, business-day adjustments, holiday calendars, ex-coupon conventions and external live market-data integrations are not yet implemented.

Day-count and settlement conventions require additional instrument-specific validation before production deployment. Risk metrics are subject to the same convention limitations as the underlying pricing engine.

## 6. Future Improvements

Planned improvements include additional market conventions, independent reference-price validation, large-scale batch pricing, performance benchmarking, market-data integration and expanded risk analytics.
