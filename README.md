# Cold Chain Shipment Intelligence Platform

Production-style demo platform for analyzing cold-chain IoT telemetry from CSV/PDF uploads and generating an AI operational shipment report with FastAPI, LangChain, React, and Gemini.

## Architecture

- `backend/app/services`: upload parsing and report orchestration
- `backend/app/analytics`: deterministic telemetry analytics engine
- `backend/app/chains`: LangChain runnable report generation pipeline
- `backend/app/prompts`: master cold-chain analyst prompt
- `frontend/src/components`: premium logistics dashboard UI

The backend never sends raw telemetry rows to the LLM. It parses files, validates telemetry, computes statistics, detects excursions and anomalies, builds structured intelligence JSON, and only then invokes the LangChain report chain.

## Run Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Set `GEMINI_API_KEY` in `backend/.env` for live Gemini reports. Without a key, the app returns an offline demo report so the product flow remains testable.

## Run Frontend

```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```

Open `http://127.0.0.1:5173`.

## Production Integration Notes

The demo upload flow is intentionally isolated. In production, replace it with a trip service flow:

- Fetch telemetry by trip ID from database/object storage
- Fetch threshold policy dynamically from shipment profile or customer SLA
- Generate reports from the trip dashboard click event
- Cache generated report content and structured context
- Move long-running AI jobs to background workers
- Add auth, tenant isolation, audit logs, and downloadable PDF exports
