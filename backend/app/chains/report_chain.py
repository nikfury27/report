import json
import os
from typing import Any, Dict

from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate, PromptTemplate
from langchain_core.runnables import RunnableLambda
from langchain_google_genai import ChatGoogleGenerativeAI

from app.parsers.report_parser import report_output_parser
from app.prompts.master_report_prompt import HUMAN_REPORT_PROMPT, MASTER_SYSTEM_PROMPT


class ShipmentReportChain:
    """LangChain runnable pipeline for converting structured analytics into narrative intelligence."""

    def __init__(self) -> None:
        load_dotenv()
        model_name = os.getenv("GEMINI_MODEL", "gemini-1.5-pro")
        api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        self.llm = None
        if api_key:
            self.llm = ChatGoogleGenerativeAI(
                model=model_name,
                temperature=0.35,
                timeout=45,
                api_key=api_key,
                convert_system_message_to_human=True,
            )
        self.context_prompt = PromptTemplate.from_template("{context}")
        self.chat_prompt = ChatPromptTemplate.from_messages(
            [
                ("system", MASTER_SYSTEM_PROMPT),
                ("human", HUMAN_REPORT_PROMPT),
            ]
        )
        self.chain = None
        if self.llm:
            self.chain = (
                RunnableLambda(self._compact_context)
                | self.context_prompt
                | RunnableLambda(lambda prompt_value: {"structured_context": prompt_value.text})
                | self.chat_prompt
                | self.llm
                | report_output_parser()
            )

    def invoke(self, context: Dict[str, Any]) -> str:
        if not (os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")):
            return self._offline_demo_report(context)
        if self.chain is None:
            raise RuntimeError("Gemini LangChain report chain was not initialized.")
        return self.chain.invoke({"context": context})

    def _compact_context(self, payload: Dict[str, Any]) -> Dict[str, str]:
        # Performance Guardrail:
        # The full telemetry log is never sent to the LLM; only computed intelligence is serialized here.
        return {"context": json.dumps(payload["context"], indent=2, default=str)}

    def _offline_demo_report(self, context: Dict[str, Any]) -> str:
        meta = context["trip_metadata"]
        temp = context["statistics"]["temperature"]
        humidity = context["statistics"]["humidity"]
        battery = context["battery_summary"]
        quality = context["shipment_quality"]
        alerts = context["alert_summary"]
        sustained = context.get("sustained_excursions", [])

        majority_line = ""
        if alerts.get("all_readings_outside_limits") or alerts.get("majority_readings_outside_limits"):
            majority_line = "\n\nThis shipment remained outside configured environmental limits for the majority or entirety of the journey."

        excursion_line = "No sustained excursions were detected."
        if sustained:
            first = sustained[0]
            excursion_line = (
                f"The longest sustained {first['metric']} excursion ran from {first['start']} to {first['end']} "
                f"for {first['duration_minutes']} minutes and reached a {first['severity']} severity classification."
            )

        charging = "Battery telemetry did not suggest charging behavior."
        if battery.get("charging_behavior_detected"):
            charging = f"Battery increased from {battery.get('start_percent')}% to {battery.get('end_percent')}%, indicating likely charging behavior during the journey."

        return f"""# AI Shipment Intelligence Report

## Executive Summary
Shipment {meta['shipment_id']} for {meta['shipment_profile']} ran from {meta['start_timestamp']} to {meta['end_timestamp']} across {meta['total_records']} telemetry records. The final shipment quality rating is {quality['rating']}.{majority_line}

## Trip Journey Narrative
The trip began at {meta['start_timestamp']} and continued for {meta['trip_duration']}. Early and sustained alert behavior should be reviewed as a possible sign of loading exposure, insufficient pre-cooling, or an active refrigeration gap when paired with operational context.

## Temperature Compliance Analysis
Temperature ranged from {temp['min']} C to {temp['max']} C with an average of {temp['average']} C. The worst temperature excursion occurred at {temp['worst_excursion_timestamp']} with a recorded value of {temp['worst_excursion_value']} C.

## Humidity Compliance Analysis
Humidity ranged from {humidity['min']}%RH to {humidity['max']}%RH with an average of {humidity['average']}%RH. The worst humidity excursion occurred at {humidity['worst_excursion_timestamp']} with a recorded value of {humidity['worst_excursion_value']}%RH.

## Battery and Sensor Health
{charging} {battery.get('reliability_note', 'Telemetry reliability should be reviewed.')}

## Movement and Operational Analysis
The shipment recorded {context['movement_summary']['moving_count']} moving readings and {context['movement_summary']['idle_count']} idle readings. Idle-linked alert windows should be treated as operational clues that may indicate warehouse holds, customs delays, parked refrigeration exposure, or refrigeration inefficiency.

## Alert and Risk Summary
The shipment generated {alerts['total_alerts']} total alerts, including {alerts['temperature_alerts']} temperature alerts, {alerts['humidity_alerts']} humidity alerts, and {alerts['severe_alerts']} severe alerts. {excursion_line}

## Final Shipment Quality Assessment
FINAL SHIPMENT RATING: {quality['rating']}. This rating is based on alert frequency, severity, sustained excursion behavior, and environmental compliance risk.

## Recommendations
- Verify pre-cooling and loading dock exposure controls.
- Review refrigeration performance during idle or stationary windows.
- Configure escalation rules for sustained excursions.
- Compare this trip with similar historical lanes before making final QA disposition.
- Store this report against the shipment record for QA review and customer-facing audit workflows.
"""
