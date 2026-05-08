import re
from typing import Iterable

import pandas as pd


REQUIRED_COLUMNS = ["timestamp", "temperature", "humidity", "battery", "latitude", "longitude", "movement"]


def normalize_column_name(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", str(name).strip().lower()).strip("_")


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [normalize_column_name(column) for column in df.columns]
    return df


def validate_required_columns(columns: Iterable[str]) -> None:
    missing = [column for column in REQUIRED_COLUMNS if column not in set(columns)]
    if missing:
        raise ValueError(f"Missing required telemetry columns: {', '.join(missing)}")


def coerce_telemetry_types(df: pd.DataFrame) -> pd.DataFrame:
    df = normalize_columns(df)
    validate_required_columns(df.columns)

    telemetry = df[REQUIRED_COLUMNS].copy()
    telemetry["timestamp"] = pd.to_datetime(telemetry["timestamp"], errors="coerce", utc=False)
    for column in ["temperature", "humidity", "battery", "latitude", "longitude"]:
        telemetry[column] = pd.to_numeric(telemetry[column], errors="coerce")
    telemetry["movement"] = telemetry["movement"].fillna("Unknown").astype(str).str.strip()

    telemetry = telemetry.dropna(subset=["timestamp", "temperature", "humidity"])
    telemetry = telemetry.sort_values("timestamp").reset_index(drop=True)

    if telemetry.empty:
        raise ValueError("No valid telemetry rows were found after parsing the upload.")
    return telemetry
