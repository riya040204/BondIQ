# Problem 1 – High-Precision Bond Pricing Engine

**Candidate Name:** Riya Patel  
**Institution & Roll Identifier:** VIT | [Enter official registration number]  
**GitHub Repository:** https://github.com/riya040204/BondIQ  
**Target Commit Hash:** [5296551241b6caa31f2757fa28db8d85504c55b8]

## 1. Problem Definition

BondIQ addresses deterministic pricing and risk analysis of fixed-income instruments. Accurate valuation requires validated bond terms, coupon schedules, accrued interest, day-count conventions and yield-based discounting.

## 2. Solution Approach and Use Case

A user submits bond terms, settlement date and yield through the REST API. BondIQ validates the input, generates future cash flows, calculates accrued interest, discounts the payments and returns clean and dirty prices. Separate endpoints calculate yield to maturity (YTM) from a market price and interest-rate risk metrics.

The engine supports annual, semiannual, quarterly and monthly coupon frequencies and multiple day-count conventions. Bisection was selected for YTM estimation because it is deterministic and does not require derivative calculations. Decimal arithmetic was selected to reduce binary floating-point representation errors.

## 3. User Interface Design

The current submission provides a REST API with interactive API documentation through FastAPI Swagger UI. A dedicated frontend dashboard is not implemented in this version.

## 4. System Architecture and Technical Approach

The modular Python architecture separates domain models, pricing, risk calculations and API routes. Pydantic validates bond terms and input constraints.

For each future cash flow, present value is calculated using periodic yield discounting. Dirty price is the sum of discounted future cash flows; clean price is dirty price minus accrued interest. YTM is estimated using bracketed bisection. Risk analytics include Macaulay Duration, Modified Duration, DV01 and Convexity.

## 5. Invariants, Concurrency and Edge Conditions

Validation rejects non-positive face values, invalid coupon rates, issue dates not preceding maturity, invalid settlement dates and unsupported yield inputs. Tests cover coupon schedules, principal repayment, day-count calculations, accrued interest, pricing, YTM and risk metrics. Finite-difference tests compare DV01 and Convexity with numerical repricing. The development test suite passed 32 tests.

The core calculation path is deterministic and uses no shared mutable pricing state. Large-scale concurrent workload guarantees have not yet been benchmarked.

## 6. Empirical Benchmarks and Performance Metrics

The recorded development test run completed with 32 passing tests in approximately 1.48 seconds. This is a test-suite execution measurement, not a pricing throughput benchmark. Large-scale latency, throughput and memory benchmarks remain future work. The environment used Python 3.13, pinned application dependencies and Docker.

## 7. Trade-Off Analysis and Scalability Limits

Decimal arithmetic and modular validation prioritize numerical clarity and maintainability over maximum raw throughput. Bisection provides predictable convergence but requires repeated pricing evaluations. At higher volumes, batch processing, profiling, optimized cash-flow generation and parallel processing of independent bonds are proposed improvements.

Current limitations include regular coupon schedules only, no irregular stubs, business-day adjustments, holiday calendars, ex-coupon conventions or live market-data integration. Instrument-specific convention validation and independent market-reference testing are needed before production use.

## 8. AI Assistance Audit Log

ChatGPT was used as an AI development assistant for implementation guidance, debugging support, test planning and documentation. Code suggestions were reviewed and tested rather than accepted without verification. The development record does not establish a specific AI-generated defect that can be confidently attributed and documented; therefore, no such incident is claimed. The implemented test suite and numerical repricing checks were used to validate the resulting calculations.
