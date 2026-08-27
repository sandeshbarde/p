"""
Data Schemas for Stage 1 Document Intelligence Layer (NWIS)
Built with Pydantic v2 for strict type & range validation.
"""
from datetime import date
from enum import Enum
from typing import Optional, List
from pydantic import BaseModel, Field, field_validator, model_validator


class EventType(str, Enum):
    MUD_LOSS = "mud_loss"
    KICK = "kick"
    STUCK_PIPE = "stuck_pipe"
    CEMENTING_ISSUE = "cementing_issue"
    TORQUE_SPIKE = "torque_spike"
    OVERPRESSURE = "overpressure"
    FISHING = "fishing"
    NPT_OTHER = "npt_other"
    OTHER = "other"


class ConfidenceLevel(str, Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class ExtractionMethod(str, Enum):
    DIGITAL_PARSE = "digital_parse"
    VLM_OCR = "vlm_ocr"
    MANUAL_FLAG = "manual_flag"


class WellHeader(BaseModel):
    well_id: str = Field(..., description="Well name / Unique Well Identifier (UWI) exactly as it appears in document")
    operator: Optional[str] = Field(default=None, description="Operating company name")
    field_name: Optional[str] = Field(default=None, description="Oilfield or exploration block name")
    spud_date: Optional[date] = Field(default=None, description="Spud / start drilling date (YYYY-MM-DD)")
    completion_date: Optional[date] = Field(default=None, description="Rig release / completion date (YYYY-MM-DD)")
    latitude: Optional[float] = Field(default=None, ge=-90.0, le=90.0, description="WGS84 Latitude between -90 and 90")
    longitude: Optional[float] = Field(default=None, ge=-180.0, le=180.0, description="WGS84 Longitude between -180 and 180")
    total_depth_m: Optional[float] = Field(default=None, ge=0.0, description="Total Depth in meters (MD or TVD)")

    @field_validator("latitude")
    @classmethod
    def validate_lat(cls, v: Optional[float]) -> Optional[float]:
        if v is not None and not (-90.0 <= v <= 90.0):
            raise ValueError(f"Latitude {v} out of valid range [-90, 90]")
        return v

    @field_validator("longitude")
    @classmethod
    def validate_lon(cls, v: Optional[float]) -> Optional[float]:
        if v is not None and not (-180.0 <= v <= 180.0):
            raise ValueError(f"Longitude {v} out of valid range [-180, 180]")
        return v


class DrillingEvent(BaseModel):
    well_id: str = Field(..., description="Well ID matching the WellHeader")
    event_type: EventType = Field(..., description="Standardized drilling event category")
    depth_m: Optional[float] = Field(default=None, ge=0.0, description="Depth in meters where the event occurred")
    formation: Optional[str] = Field(default=None, description="Lithological formation name if identified")
    event_date: Optional[date] = Field(default=None, description="Date of the event (YYYY-MM-DD)")
    description: str = Field(..., min_length=3, description="Detailed explanation of what happened (the EVENT)")
    symptom: Optional[str] = Field(default=None, description="Observed indicator (e.g., torque spike, flow delta)")
    action_taken: Optional[str] = Field(default=None, description="Remediation or mitigation procedure taken (the ACTION)")
    confidence: ConfidenceLevel = Field(default=ConfidenceLevel.HIGH, description="Extraction confidence rating")
    source_page: Optional[int] = Field(default=None, ge=1, description="1-indexed source document page number")
    source_snippet: Optional[str] = Field(default=None, description="Verbatim source excerpt (<25 words) for human auditability")


class ExtractionResult(BaseModel):
    source_doc: str = Field(..., description="Filename or path of the processed PDF")
    extraction_method: ExtractionMethod = Field(..., description="Method used to extract content")
    well_header: WellHeader = Field(..., description="Extracted well header properties")
    events: List[DrillingEvent] = Field(default_factory=list, description="List of extracted drilling events")
    overall_confidence: ConfidenceLevel = Field(default=ConfidenceLevel.HIGH, description="Overall document confidence")
    processing_notes: Optional[str] = Field(default=None, description="Processing logs, flags, or validation warnings")
