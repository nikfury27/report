from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from pydantic import ValidationError

from app.models.schemas import Thresholds
from app.services.report_service import ReportService

router = APIRouter(tags=["reports"])
report_service = ReportService()


@router.post("/shipments/preview")
async def preview_shipment(file: UploadFile = File(...)):
    try:
        preview = await report_service.preview_upload(file)
        return preview
    except (ValueError, ValidationError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Unable to parse shipment file.") from exc


@router.post("/shipments/report")
async def generate_report(
    file: UploadFile = File(...),
    temperature_min: float = Form(...),
    temperature_max: float = Form(...),
    humidity_min: float = Form(...),
    humidity_max: float = Form(...),
    shipment_id: str = Form("DEMO-UPLOAD"),
    shipment_profile: str = Form("Cold-chain cargo"),
):
    try:
        thresholds = Thresholds(
            temperature_min=temperature_min,
            temperature_max=temperature_max,
            humidity_min=humidity_min,
            humidity_max=humidity_max,
        )
        return await report_service.generate_report(
            file=file,
            thresholds=thresholds,
            shipment_id=shipment_id,
            shipment_profile=shipment_profile,
        )
    except (ValueError, ValidationError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except TimeoutError as exc:
        raise HTTPException(status_code=504, detail="AI report generation timed out.") from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Unable to generate shipment report.") from exc
