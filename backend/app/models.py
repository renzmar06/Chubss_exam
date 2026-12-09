"""Request/response contracts for the AI Demand Intake Plugin."""

from __future__ import annotations

from datetime import date, datetime
from enum import Enum
from typing import Any, Optional
from uuid import UUID

from pydantic import BaseModel, Field, field_validator


class ValidationStatus(str, Enum):
    READY = "ready"
    INCOMPLETE = "incomplete"


class TriageBand(str, Enum):
    FAST_TRACK = "Fast-Track"
    STANDARD_REVIEW = "Standard Review"
    NEEDS_ENRICHMENT = "Needs Enrichment"


class IntakeRequest(BaseModel):
    raw_text: str = Field(..., description="Natural-language demand request")
    requester_name: Optional[str] = Field(None, description="Optional requester display name")
    requester_email: Optional[str] = Field(None, description="Optional requester email")
    source_system: str = Field(
        default="intake-plugin",
        description="Origin system tag for audit / Clarity mapping",
    )

    @field_validator("raw_text")
    @classmethod
    def raw_text_must_not_be_blank(cls, value: str) -> str:
        if not value or not value.strip():
            raise ValueError("raw_text must not be blank")
        return value.strip()


class FieldExtraction(BaseModel):
    value: Any = None
    confidence: float = Field(ge=0.0, le=1.0, default=0.0)
    evidence: Optional[str] = None


class ExtractionResult(BaseModel):
    title: FieldExtraction
    description: FieldExtraction
    business_unit: FieldExtraction
    strategic_objective: FieldExtraction
    estimated_cost_usd: FieldExtraction
    resource_roles: FieldExtraction
    requested_start: FieldExtraction
    benefit_summary: FieldExtraction
    priority_hint: FieldExtraction


class ValidationResult(BaseModel):
    status: ValidationStatus
    missing_fields: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


class TriageFactor(BaseModel):
    factor: str
    points: int
    detail: str


class TriageResult(BaseModel):
    score: int = Field(ge=0, le=100)
    band: TriageBand
    rationale: list[TriageFactor]
    recommended_next_step: str


class ClarityPayload(BaseModel):
    """Subset of Broadcom Clarity Idea/Demand-shaped fields for hand-off."""

    name: str
    code: str
    description: str
    status: str
    priority: str
    category: str
    idea_type: str = Field(alias="type")
    requested_by: Optional[str] = None
    manager: Optional[str] = None
    business_unit: Optional[str] = None
    strategic_alignment: Optional[str] = None
    estimated_cost: Optional[float] = None
    currency_code: str = "USD"
    benefit: Optional[str] = None
    schedule_start: Optional[date] = None
    resource_roles: list[str] = Field(default_factory=list)
    triage_score: int
    triage_band: str
    source: str
    custom_attributes: dict[str, Any] = Field(default_factory=dict)

    model_config = {"populate_by_name": True}


class IntakeResponse(BaseModel):
    intake_id: UUID
    processed_at: datetime
    raw_text: str
    extraction: ExtractionResult
    validation: ValidationResult
    triage: TriageResult
    clarity_payload: ClarityPayload


class HealthResponse(BaseModel):
    status: str
    service: str
    version: str
