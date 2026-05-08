from io import BytesIO
from typing import Tuple

import pandas as pd
import pdfplumber

from app.utils.dataframe import coerce_telemetry_types, normalize_columns


class FileParserService:
    """Parse demo uploads into a normalized telemetry DataFrame."""

    async def parse_upload(self, file) -> Tuple[pd.DataFrame, str]:
        content = await file.read()
        if not content:
            raise ValueError("Uploaded file is empty.")

        file_name = (file.filename or "").lower()
        if file_name.endswith(".csv"):
            return self._parse_csv(content), "csv"
        if file_name.endswith(".pdf"):
            return self._parse_pdf(content), "pdf"
        raise ValueError("Unsupported file type. Upload a CSV or PDF shipment report.")

    def _parse_csv(self, content: bytes) -> pd.DataFrame:
        try:
            df = pd.read_csv(BytesIO(content), skipinitialspace=True)
        except Exception as exc:
            raise ValueError("CSV could not be parsed. Check the delimiter and header row.") from exc
        return coerce_telemetry_types(df)

    def _parse_pdf(self, content: bytes) -> pd.DataFrame:
        frames = []
        text_rows = []

        try:
            with pdfplumber.open(BytesIO(content)) as pdf:
                for page in pdf.pages:
                    for table in page.extract_tables() or []:
                        if not table or len(table) < 2:
                            continue
                        headers = table[0]
                        rows = table[1:]
                        frames.append(pd.DataFrame(rows, columns=headers))

                    text = page.extract_text() or ""
                    text_rows.extend(self._extract_csv_like_rows(text))
        except Exception as exc:
            raise ValueError("PDF could not be parsed. Try a text-based PDF with telemetry tables.") from exc

        if frames:
            for frame in frames:
                try:
                    return coerce_telemetry_types(frame)
                except ValueError:
                    continue

        if text_rows:
            df = pd.DataFrame(text_rows[1:], columns=text_rows[0])
            return coerce_telemetry_types(df)

        pymupdf_rows = self._extract_with_pymupdf(content)
        if pymupdf_rows:
            df = pd.DataFrame(pymupdf_rows[1:], columns=pymupdf_rows[0])
            return coerce_telemetry_types(df)

        # Future Enhancement:
        # Add OCR fallback for scanned carrier reports and chart-only PDFs.
        raise ValueError("No telemetry table was found in the PDF.")

    def _extract_csv_like_rows(self, text: str):
        rows = []
        for line in text.splitlines():
            if "," not in line:
                continue
            cells = [cell.strip() for cell in line.split(",")]
            normalized = [str(cell).lower() for cell in cells]
            if "timestamp" in normalized or len(cells) >= 7:
                rows.append(cells[:7])

        if rows and "timestamp" not in [cell.lower() for cell in rows[0]]:
            rows.insert(0, ["timestamp", "temperature", "humidity", "battery", "latitude", "longitude", "movement"])
        return rows

    def _extract_with_pymupdf(self, content: bytes):
        # PDF Fallback Layer:
        # PyMuPDF is useful for shipment reports where text extraction works but table boundaries are not preserved.
        try:
            import fitz

            document = fitz.open(stream=content, filetype="pdf")
            text = "\n".join(page.get_text("text") for page in document)
        except Exception:
            return []
        finally:
            try:
                document.close()
            except Exception:
                pass
        return self._extract_csv_like_rows(text)
