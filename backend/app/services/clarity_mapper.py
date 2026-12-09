"""Map validated intake results to a Clarity-shaped Idea/Demand payload."""

from __future__ import annotations

import re
from datetime import date
from typing import Optional

from app.models import (
    ClarityPayload,
    ExtractionResult,
    IntakeRequest,
    TriageResult,
    ValidationResult,
    ValidationStatus,
)


PRIORITY_MAP = {
    "critical": "Critical",
    "high": "High",
    "medium": "Medium",
    "low": "Low",
}


def _slug_code(title: str, intake_suffix: str) -> str:
    slug = re.sub(r"[^A-Za-z0-9]+", "-", title.upper()).strip("-")
    slug = slug[:24] or "DEMAND"
    return f"IDEA-{slug}-{intake_suffix}"


def _parse_start(value: Optional[str]) -> Optional[date]:
    if not value:
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def to_clarity_payload(
    *,
    intake_id: str,
    request: IntakeRequest,
    extraction: ExtractionResult,
    validation: ValidationResult,
    triage: TriageResult,
) -> ClarityPayload:
    title = str(extraction.title.value or "Untitled Demand")
    description = str(extraction.description.value or request.raw_text)
    roles = extraction.resource_roles.value if isinstance(extraction.resource_roles.value, list) else []
    priority_hint = str(extraction.priority_hint.value or "medium").lower()
    clarity_status = (
        "Submitted"
        if validation.status == ValidationStatus.READY
        else "Draft - Incomplete"
    )

    return ClarityPayload(
        name=title[:80],
        code=_slug_code(title, intake_id[:8].upper()),
        description=description,
        status=clarity_status,
        priority=PRIORITY_MAP.get(priority_hint, "Medium"),
        category="IT Demand",
        type="Major Initiative" if (extraction.estimated_cost_usd.value or 0) >= 500_000 else "Enhancement",
        requested_by=request.requester_name or request.requester_email,
        manager=None,
        business_unit=extraction.business_unit.value,
        strategic_alignment=extraction.strategic_objective.value,
        estimated_cost=extraction.estimated_cost_usd.value,
        currency_code="USD",
        benefit=extraction.benefit_summary.value,
        schedule_start=_parse_start(extraction.requested_start.value),
        resource_roles=roles,
        triage_score=triage.score,
        triage_band=triage.band.value,
        source=request.source_system,
        custom_attributes={
            "intake_id": intake_id,
            "validation_status": validation.status.value,
            "missing_fields": validation.missing_fields,
            "warnings": validation.warnings,
            "recommended_next_step": triage.recommended_next_step,
        },
    )
