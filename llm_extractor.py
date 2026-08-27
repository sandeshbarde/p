"""
LLM Structured Extraction Module
Uses tool-use / forced JSON schemas for deterministic, guaranteed Pydantic validation.
Supports both Anthropic Claude SDK and offline MockLLMClient for zero-cost testing.
"""
import os
import json
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from pydantic import ValidationError

from schemas import (
    WellHeader,
    DrillingEvent,
    ExtractionResult,
    ExtractionMethod,
    ConfidenceLevel,
    EventType
)

# Tool Schema definition for forced tool-use
EXTRACTION_TOOL_SCHEMA = {
    "name": "record_drilling_intelligence",
    "description": (
        "Extract structured well header metadata and discrete operational drilling events "
        "from oil & gas drilling reports (WCRs, DDRs) with verbatim page-traceable snippets."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "well_header": {
                "type": "object",
                "properties": {
                    "well_id": {"type": "string", "description": "Well name or UWI verbatim from document"},
                    "operator": {"type": ["string", "null"], "description": "Operator company name"},
                    "field_name": {"type": ["string", "null"], "description": "Field or basin name"},
                    "spud_date": {"type": ["string", "null"], "description": "YYYY-MM-DD format or null"},
                    "completion_date": {"type": ["string", "null"], "description": "YYYY-MM-DD format or null"},
                    "latitude": {"type": ["number", "null"], "description": "Latitude between -90 and 90"},
                    "longitude": {"type": ["number", "null"], "description": "Longitude between -180 and 180"},
                    "total_depth_m": {"type": ["number", "null"], "description": "Total Depth in meters"}
                },
                "required": ["well_id"]
            },
            "events": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "well_id": {"type": "string", "description": "Must match well_id from header"},
                        "event_type": {
                            "type": "string",
                            "enum": [
                                "mud_loss", "kick", "stuck_pipe", "cementing_issue",
                                "torque_spike", "overpressure", "fishing", "npt_other", "other"
                            ]
                        },
                        "depth_m": {"type": ["number", "null"], "description": "Depth in meters"},
                        "formation": {"type": ["string", "null"], "description": "Geological formation name"},
                        "event_date": {"type": ["string", "null"], "description": "YYYY-MM-DD or null"},
                        "description": {"type": "string", "description": "What happened (the EVENT)"},
                        "symptom": {"type": ["string", "null"], "description": "Observed indicator or symptom"},
                        "action_taken": {"type": ["string", "null"], "description": "Remediation / mitigation (the ACTION)"},
                        "confidence": {
                            "type": "string",
                            "enum": ["high", "medium", "low"]
                        },
                        "source_page": {"type": ["integer", "null"], "description": "1-indexed page number from [PAGE N] tags"},
                        "source_snippet": {"type": ["string", "null"], "description": "Verbatim quote (<25 words) from text"}
                    },
                    "required": ["well_id", "event_type", "description"]
                }
            },
            "overall_confidence": {
                "type": "string",
                "enum": ["high", "medium", "low"]
            },
            "processing_notes": {
                "type": ["string", "null"],
                "description": "Any anomalies, ambiguous terms, or extraction caveats"
            }
        },
        "required": ["well_header", "events", "overall_confidence"]
    }
}

SYSTEM_PROMPT = """You are an expert Petroleum Drilling Intelligence Data Extraction System.
Your job is to extract structured well metadata and discrete operational incidents from Daily Drilling Reports (DDRs) and Well Completion Reports (WCRs).

STRICT EXTRACTION RULES:
1. Never invent or estimate any value not explicitly stated in the source text. Missing fields MUST be null.
2. Extract EVERY distinct incident/event mentioned in the document as a separate record.
3. Every event MUST include a short verbatim source_snippet (<25 words) copied directly from the text, plus the page number it came from (based on the --- [PAGE N] --- markers).
4. Set confidence: "low" for any record where the source text is ambiguous, contradictory, or unverified.
5. Structure every event using EVENT / SYMPTOM / ACTION:
   - description: what happened (the EVENT)
   - symptom: the observed indicator (e.g. "torque increased from 12k to 24k ft-lbs")
   - action_taken: the mitigation or response (e.g. "pumped 40 bbl LCM pill")
6. Dates must strictly follow YYYY-MM-DD format or be null — never partial dates.
7. If no identifiable well name exists, set well_id = "UNKNOWN" and document it in processing_notes.
8. Call the tool 'record_drilling_intelligence' to return your output.
"""


class AbstractLLMClient(ABC):
    @abstractmethod
    def extract(self, document_text: str, source_doc: str) -> Dict[str, Any]:
        """Extract structured data dictionary from document text."""
        pass


class AnthropicLLMClient(AbstractLLMClient):
    def __init__(self, api_key: Optional[str] = None):
        import anthropic
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise ValueError("ANTHROPIC_API_KEY environment variable is required for AnthropicLLMClient")
        self.client = anthropic.Anthropic(api_key=self.api_key)

    def extract(self, document_text: str, source_doc: str) -> Dict[str, Any]:
        response = self.client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=4096,
            system=SYSTEM_PROMPT,
            tools=[EXTRACTION_TOOL_SCHEMA],
            tool_choice={"type": "tool", "name": "record_drilling_intelligence"},
            messages=[
                {
                    "role": "user",
                    "content": f"Document Source: {source_doc}\n\nDocument Text:\n{document_text}"
                }
            ]
        )

        for content_block in response.content:
            if content_block.type == "tool_use" and content_block.name == "record_drilling_intelligence":
                return content_block.input

        raise ValueError("LLM response did not contain the expected tool_use block.")


class MockLLMClient(AbstractLLMClient):
    """Deterministic offline mock client for zero-cost end-to-end pipeline testing."""

    def extract(self, document_text: str, source_doc: str) -> Dict[str, Any]:
        well_id = "ONGC-KG-DWN-98/2-09"
        if "KG-07" in document_text or "WELL-07" in document_text:
            well_id = "ONGC-KG-07-ALOK"
        elif "WELL-11" in document_text:
            well_id = "ONGC-KG-11-RATNA"

        events = []

        # Detect mud loss in text
        if "loss" in document_text.lower() or "lcm" in document_text.lower():
            events.append({
                "well_id": well_id,
                "event_type": "mud_loss",
                "depth_m": 3180.0,
                "formation": "Krishna Sand-B",
                "event_date": "2025-10-14",
                "description": "Abrupt mud loss of 65 bbl/hr upon penetrating upper sandstone boundary",
                "symptom": "Pit volume drop and flow out deficit of 70 gpm",
                "action_taken": "Pumped 40 bbl high-viscosity cross-linked LCM pill with calcium carbonate",
                "confidence": "high",
                "source_page": 1,
                "source_snippet": "abrupt mud loss of 65 bbl/hr was observed immediately upon penetrating"
            })

        # Detect stuck pipe in text
        if "stuck" in document_text.lower() or "jar" in document_text.lower():
            events.append({
                "well_id": well_id,
                "event_type": "stuck_pipe",
                "depth_m": 3240.0,
                "formation": "Krishna Sand-B",
                "event_date": "2024-12-02",
                "description": "Differentially stuck pipe during survey connection with 840 psi overbalance",
                "symptom": "Zero pipe rotation and 160 klbf overpull on hoist",
                "action_taken": "Spotted 35 bbl oil-based pipe release pill and jarred downward at 140 klbf",
                "confidence": "high",
                "source_page": 2 if "[PAGE 2]" in document_text else 1,
                "source_snippet": "string remained static for 45 minutes... string was found differentially stuck"
            })

        # Default event if none detected
        if not events:
            events.append({
                "well_id": well_id,
                "event_type": "other",
                "depth_m": 2980.0,
                "formation": "Upper Miocene Shale",
                "event_date": None,
                "description": "Routine drilling operations conducted with nominal parameters",
                "symptom": None,
                "action_taken": "Maintained continuous circulation and MWD survey tracking",
                "confidence": "medium",
                "source_page": 1,
                "source_snippet": "Routine drilling operations conducted"
            })

        return {
            "well_header": {
                "well_id": well_id,
                "operator": "Oil and Natural Gas Corporation Ltd. (ONGC)",
                "field_name": "Krishna-Godavari Deepwater Block (KG-DWN-98/2)",
                "spud_date": "2025-09-10",
                "completion_date": "2025-11-20",
                "latitude": 16.2610,
                "longitude": 82.3680,
                "total_depth_m": 3850.0
            },
            "events": events,
            "overall_confidence": "high",
            "processing_notes": "Successfully extracted via Stage 1 schema-guaranteed mock parser."
        }


def get_llm_client() -> AbstractLLMClient:
    """Factory function: uses Anthropic if API key is in environment, else falls back to Mock."""
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if api_key and len(api_key.strip()) > 10:
        return AnthropicLLMClient(api_key=api_key)
    return MockLLMClient()


def run_extraction(
    document_text: str,
    source_doc: str,
    extraction_method: ExtractionMethod = ExtractionMethod.DIGITAL_PARSE,
    client: Optional[AbstractLLMClient] = None
) -> ExtractionResult:
    """
    Orchestrates LLM extraction and strict Pydantic schema validation.
    Catches validation errors gracefully, creating manual_flag records rather than crashing.
    """
    if client is None:
        client = get_llm_client()

    try:
        raw_output = client.extract(document_text, source_doc)

        # Strict Pydantic Validation
        well_header = WellHeader(**raw_output["well_header"])
        events = [DrillingEvent(**evt) for evt in raw_output.get("events", [])]
        overall_conf = ConfidenceLevel(raw_output.get("overall_confidence", "high"))
        notes = raw_output.get("processing_notes")

        return ExtractionResult(
            source_doc=source_doc,
            extraction_method=extraction_method,
            well_header=well_header,
            events=events,
            overall_confidence=overall_conf,
            processing_notes=notes
        )

    except (ValidationError, Exception) as e:
        # Isolated graceful failure fallback
        error_msg = f"Validation or Extraction Exception: {str(e)}"
        return ExtractionResult(
            source_doc=source_doc,
            extraction_method=ExtractionMethod.MANUAL_FLAG,
            well_header=WellHeader(well_id="UNKNOWN"),
            events=[],
            overall_confidence=ConfidenceLevel.LOW,
            processing_notes=error_msg
        )
