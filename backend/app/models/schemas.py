from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field, model_validator


class Thresholds(BaseModel):
    temperature_min: float = Field(..., description="Minimum compliant temperature in Celsius")
    temperature_max: float = Field(..., description="Maximum compliant temperature in Celsius")
    humidity_min: float = Field(..., description="Minimum compliant relative humidity")
    humidity_max: float = Field(..., description="Maximum compliant relative humidity")

    @model_validator(mode="after")
    def validate_ranges(self):
        if self.temperature_min > self.temperature_max:
            raise ValueError("Temperature minimum must be less than or equal to temperature maximum.")
        if self.humidity_min > self.humidity_max:
            raise ValueError("Humidity minimum must be less than or equal to humidity maximum.")
        return self


class UploadPreview(BaseModel):
    file_name: str
    file_type: str
    total_records: int
    detected_columns: List[str]
    trip_start: Optional[str] = None
    trip_end: Optional[str] = None
    trip_duration: Optional[str] = None
    status: str


class ReportResponse(BaseModel):
    report: str
    structured_context: Dict[str, Any]
    preview: UploadPreview
