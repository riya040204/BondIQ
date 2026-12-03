
from fastapi import FastAPI

app = FastAPI(
    title="BondIQ API",
    description="Enterprise Fixed-Income Pricing and Analytics Platform",
    version="0.1.0",
)


@app.get("/")
async def root():
    return {
        "application": "BondIQ",
        "message": "Fixed-Income Intelligence Platform",
        "version": "0.1.0",
        "status": "operational",
    }


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "service": "bondiq-api",
    }
