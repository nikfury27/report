from dataclasses import dataclass
from typing import Any, Dict, List

import numpy as np
import pandas as pd

from app.models.schemas import Thresholds
from app.utils.time import format_duration


@dataclass
class TelemetryAnalyticsEngine:
    """Compute shipment intelligence before the LLM sees anything."""

    sustained_minutes: int = 30

    def analyze(self, df: pd.DataFrame, thresholds: Thresholds, shipment_id: str, shipment_profile: str) -> Dict[str, Any]:
        df = df.copy()
        df["temp_violation"] = (df.temperature < thresholds.temperature_min) | (df.temperature > thresholds.temperature_max)
        df["humidity_violation"] = (df.humidity < thresholds.humidity_min) | (df.humidity > thresholds.humidity_max)
        df["any_violation"] = df["temp_violation"] | df["humidity_violation"]
        df["severity"] = df.apply(lambda row: self._row_severity(row, thresholds), axis=1)

        trip_metadata = self._trip_metadata(df, shipment_id, shipment_profile)
        temperature = self._environment_stats(df, "temperature", thresholds.temperature_min, thresholds.temperature_max)
        humidity = self._environment_stats(df, "humidity", thresholds.humidity_min, thresholds.humidity_max)
        battery = self._battery_summary(df)
        movement = self._movement_summary(df)
        excursions = self._excursions(df, thresholds)
        alerts = self._alert_summary(df, excursions)
        anomalies = self._anomalies(df, thresholds)
        quality = self._quality(df, alerts, excursions)

        return {
            "trip_metadata": trip_metadata,
            "thresholds": thresholds.model_dump(),
            "statistics": {"temperature": temperature, "humidity": humidity},
            "movement_summary": movement,
            "battery_summary": battery,
            "alert_summary": alerts,
            "sustained_excursions": excursions,
            "critical_events": self._critical_events(df, thresholds),
            "anomaly_summary": anomalies,
            "shipment_quality": quality,
        }

    def _trip_metadata(self, df: pd.DataFrame, shipment_id: str, shipment_profile: str) -> Dict[str, Any]:
        start = df.timestamp.min()
        end = df.timestamp.max()
        intervals = df.timestamp.diff().dropna().dt.total_seconds().div(60)
        reporting_interval = None
        if not intervals.empty:
            reporting_interval = f"{round(float(intervals.median()), 1)} minutes median"

        return {
            "shipment_id": shipment_id,
            "shipment_profile": shipment_profile,
            "start_timestamp": str(start),
            "end_timestamp": str(end),
            "trip_duration": format_duration(end - start),
            "total_records": int(len(df)),
            "reporting_interval": reporting_interval,
        }

    def _environment_stats(self, df: pd.DataFrame, column: str, low: float, high: float) -> Dict[str, Any]:
        values = df[column]
        violation_mask = (values < low) | (values > high)
        deltas = np.where(values < low, low - values, np.where(values > high, values - high, 0))
        worst_idx = int(np.argmax(deltas)) if len(deltas) else 0

        return {
            "min": round(float(values.min()), 2),
            "max": round(float(values.max()), 2),
            "average": round(float(values.mean()), 2),
            "breach_count": int(violation_mask.sum()),
            "breach_percentage": round(float(violation_mask.mean() * 100), 2),
            "worst_excursion_value": round(float(values.iloc[worst_idx]), 2),
            "worst_excursion_timestamp": str(df.timestamp.iloc[worst_idx]),
            "longest_violation_duration": self._longest_violation_duration(df, violation_mask),
        }

    def _battery_summary(self, df: pd.DataFrame) -> Dict[str, Any]:
        battery = df.battery.dropna()
        if battery.empty:
            return {"available": False, "reliability_note": "Battery telemetry was unavailable."}

        diffs = battery.diff().fillna(0)
        sudden_drops = int((diffs < -15).sum())
        jumps = int((diffs > 15).sum())
        return {
            "available": True,
            "start_percent": round(float(battery.iloc[0]), 2),
            "end_percent": round(float(battery.iloc[-1]), 2),
            "net_change": round(float(battery.iloc[-1] - battery.iloc[0]), 2),
            "charging_behavior_detected": bool((diffs > 2).sum() >= 3 or battery.iloc[-1] > battery.iloc[0] + 5),
            "sudden_drops": sudden_drops,
            "abnormal_jumps": jumps,
            "low_battery_risk": bool(battery.min() < 20),
            "reliability_note": "Telemetry appears stable." if sudden_drops == 0 else "Battery drops may affect sensor reliability.",
        }

    def _movement_summary(self, df: pd.DataFrame) -> Dict[str, Any]:
        movement = df.movement.str.lower()
        moving = int(movement.str.contains("mov", na=False).sum())
        idle = int(movement.str.contains("idle|stop|stationary|park", regex=True, na=False).sum())
        stationary_windows = self._state_windows(df, movement.str.contains("idle|stop|stationary|park", regex=True, na=False), "Idle")
        return {
            "moving_count": moving,
            "idle_count": idle,
            "movement_ratio": round(moving / max(len(df), 1), 3),
            "major_stationary_periods": stationary_windows[:5],
            "operational_inferences": [
                "Idle windows are operational indicators only and may represent loading, customs, warehouse holds, or parked refrigeration exposure."
            ],
        }

    def _excursions(self, df: pd.DataFrame, thresholds: Thresholds) -> List[Dict[str, Any]]:
        excursions = []
        for metric, mask, low, high in [
            ("temperature", df.temp_violation, thresholds.temperature_min, thresholds.temperature_max),
            ("humidity", df.humidity_violation, thresholds.humidity_min, thresholds.humidity_max),
        ]:
            for window in self._state_windows(df, mask, metric):
                if window["duration_minutes"] >= self.sustained_minutes:
                    values = df.loc[window["start_index"] : window["end_index"], metric]
                    excursions.append(
                        {
                            "metric": metric,
                            "start": window["start"],
                            "end": window["end"],
                            "duration_minutes": window["duration_minutes"],
                            "min": round(float(values.min()), 2),
                            "max": round(float(values.max()), 2),
                            "threshold_min": low,
                            "threshold_max": high,
                            "severity": self._excursion_severity(values, low, high),
                            "coincided_with_idle": bool(
                                df.loc[window["start_index"] : window["end_index"], "movement"].str.lower().str.contains("idle|stop|stationary|park", regex=True).mean() > 0.5
                            ),
                        }
                    )
        return excursions

    def _alert_summary(self, df: pd.DataFrame, excursions: List[Dict[str, Any]]) -> Dict[str, Any]:
        return {
            "total_alerts": int(df.any_violation.sum()),
            "temperature_alerts": int(df.temp_violation.sum()),
            "humidity_alerts": int(df.humidity_violation.sum()),
            "severe_alerts": int((df.severity == "SEVERE").sum()),
            "sustained_alerts": len(excursions),
            "clustered_alert_periods": self._state_windows(df, df.any_violation, "Any alert")[:5],
            "all_readings_outside_limits": bool(df.any_violation.all()),
            "majority_readings_outside_limits": bool(df.any_violation.mean() >= 0.5),
        }

    def _critical_events(self, df: pd.DataFrame, thresholds: Thresholds) -> List[Dict[str, Any]]:
        events = []
        severe = df[df.severity == "SEVERE"].head(10)
        for _, row in severe.iterrows():
            events.append(
                {
                    "timestamp": str(row.timestamp),
                    "temperature": round(float(row.temperature), 2),
                    "humidity": round(float(row.humidity), 2),
                    "battery": None if pd.isna(row.battery) else round(float(row.battery), 2),
                    "movement": row.movement,
                    "severity": row.severity,
                    "reason": self._event_reason(row, thresholds),
                }
            )
        return events

    def _anomalies(self, df: pd.DataFrame, thresholds: Thresholds) -> Dict[str, Any]:
        temp_diff = df.temperature.diff().abs().fillna(0)
        humidity_diff = df.humidity.diff().abs().fillna(0)
        early_window = max(int(len(df) * 0.2), 1)
        early_alert_ratio = float(df.any_violation.head(early_window).mean())
        corr = df[["temperature", "humidity"]].corr().iloc[0, 1] if len(df) > 2 else np.nan
        return {
            "temperature_spikes": int((temp_diff > 4).sum()),
            "humidity_instability_events": int((humidity_diff > 10).sum()),
            "early_alert_cluster": bool(early_alert_ratio > 0.6),
            "temperature_humidity_correlation": None if pd.isna(corr) else round(float(corr), 3),
            "possible_loading_exposure": bool(early_alert_ratio > 0.6),
            "prolonged_overheating": bool((df.temperature > thresholds.temperature_max).mean() > 0.5),
            "prolonged_humidity_non_compliance": bool(((df.humidity < thresholds.humidity_min) | (df.humidity > thresholds.humidity_max)).mean() > 0.5),
        }

    def _quality(self, df: pd.DataFrame, alerts: Dict[str, Any], excursions: List[Dict[str, Any]]) -> Dict[str, Any]:
        violation_ratio = alerts["total_alerts"] / max(len(df), 1)
        severe_sustained = any(item["severity"] == "SEVERE" and item["duration_minutes"] >= 60 for item in excursions)
        if violation_ratio >= 0.75 or severe_sustained:
            rating = "CRITICAL"
        elif violation_ratio >= 0.5 or alerts["severe_alerts"] > 0:
            rating = "POOR"
        elif violation_ratio >= 0.2 or excursions:
            rating = "MODERATE"
        elif violation_ratio > 0:
            rating = "GOOD"
        else:
            rating = "EXCELLENT"
        return {"rating": rating, "violation_ratio": round(violation_ratio, 3), "rationale": "Based on alert frequency, severity, and sustained excursion behavior."}

    def _state_windows(self, df: pd.DataFrame, mask, label: str) -> List[Dict[str, Any]]:
        windows = []
        active_start = None
        mask = list(mask)
        for idx, is_active in enumerate(mask + [False]):
            if is_active and active_start is None:
                active_start = idx
            elif not is_active and active_start is not None:
                end_idx = idx - 1
                start_time = df.timestamp.iloc[active_start]
                end_time = df.timestamp.iloc[end_idx]
                duration = max((end_time - start_time).total_seconds() / 60, 0)
                windows.append(
                    {
                        "label": label,
                        "start": str(start_time),
                        "end": str(end_time),
                        "duration_minutes": round(float(duration), 1),
                        "records": int(end_idx - active_start + 1),
                        "start_index": int(active_start),
                        "end_index": int(end_idx),
                    }
                )
                active_start = None
        return sorted(windows, key=lambda item: item["duration_minutes"], reverse=True)

    def _longest_violation_duration(self, df: pd.DataFrame, mask) -> str | None:
        windows = self._state_windows(df, mask, "violation")
        if not windows:
            return None
        return format_duration(pd.Timedelta(minutes=windows[0]["duration_minutes"]))

    def _row_severity(self, row, thresholds: Thresholds) -> str:
        deviations = [
            max(thresholds.temperature_min - row.temperature, row.temperature - thresholds.temperature_max, 0),
            max(thresholds.humidity_min - row.humidity, row.humidity - thresholds.humidity_max, 0),
        ]
        worst = max(deviations)
        if worst > 5:
            return "SEVERE"
        if worst > 2:
            return "MODERATE"
        if worst > 0:
            return "MINOR"
        return "NORMAL"

    def _excursion_severity(self, values, low: float, high: float) -> str:
        worst = float(max((low - values).max(), (values - high).max(), 0))
        if worst > 5:
            return "SEVERE"
        if worst > 2:
            return "MODERATE"
        if worst > 0:
            return "MINOR"
        return "NORMAL"

    def _event_reason(self, row, thresholds: Thresholds) -> str:
        reasons = []
        if row.temperature > thresholds.temperature_max:
            reasons.append("temperature above maximum")
        if row.temperature < thresholds.temperature_min:
            reasons.append("temperature below minimum")
        if row.humidity > thresholds.humidity_max:
            reasons.append("humidity above maximum")
        if row.humidity < thresholds.humidity_min:
            reasons.append("humidity below minimum")
        return ", ".join(reasons)
