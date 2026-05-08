from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.reports import router as reports_router


app = FastAPI(
    title="Cold Chain Shipment Intelligence API",
    description="AI-powered telemetry analytics and operational shipment report generation.",
    version="0.1.0",
)

# Production Integration Point:
# Restrict CORS to trusted dashboard domains once this demo is deployed behind auth.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(reports_router, prefix="/api")


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "cold-chain-shipment-intelligence"}
