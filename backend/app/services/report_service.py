from app.analytics.telemetry_engine import TelemetryAnalyticsEngine
from app.chains.report_chain import ShipmentReportChain
from app.models.schemas import ReportResponse, Thresholds, UploadPreview
from app.services.file_parser import FileParserService
from app.utils.time import format_duration


class ReportService:
    def __init__(self) -> None:
        self.parser = FileParserService()
        self.analytics = TelemetryAnalyticsEngine()
        self.report_chain = ShipmentReportChain()

    async def preview_upload(self, file) -> UploadPreview:
        df, file_type = await self.parser.parse_upload(file)
        return self._preview(file.filename, file_type, df)

    async def generate_report(self, file, thresholds: Thresholds, shipment_id: str, shipment_profile: str) -> ReportResponse:
        # TODO: Replace uploaded CSV/PDF flow with trip telemetry service integration.
        # Production Integration Point:
        # Fetch telemetry dynamically from DB/API using shipment_id, then fetch thresholds from policy service.
        df, file_type = await self.parser.parse_upload(file)
        preview = self._preview(file.filename, file_type, df)
        structured_context = self.analytics.analyze(df, thresholds, shipment_id, shipment_profile)
        report = self.report_chain.invoke(structured_context)

        # TODO: Store generated reports in database/object storage and return cached report IDs.
        # Future Enhancement: Trigger this generation directly from a trip dashboard card click event.
        return ReportResponse(report=report, structured_context=structured_context, preview=preview)

    def _preview(self, file_name: str, file_type: str, df) -> UploadPreview:
        start = df.timestamp.min()
        end = df.timestamp.max()
        return UploadPreview(
            file_name=file_name,
            file_type=file_type.upper(),
            total_records=int(len(df)),
            detected_columns=list(df.columns),
            trip_start=str(start),
            trip_end=str(end),
            trip_duration=format_duration(end - start),
            status="Telemetry parsed successfully",
        )
