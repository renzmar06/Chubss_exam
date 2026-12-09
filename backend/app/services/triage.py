"""Deterministic triage scoring — see docs/triage-logic.md."""

from __future__ import annotations

from app.models import (
    ExtractionResult,
    TriageBand,
    TriageFactor,
    TriageResult,
    ValidationResult,
    ValidationStatus,
)
from app.services.extractor import STRATEGIC_THEMES
from app.services.validator import MANDATORY_FIELDS


def _count_present_mandatory(extraction: ExtractionResult) -> int:
    present = 0
    for name in MANDATORY_FIELDS:
        value = getattr(extraction, name).value
        if value is None:
            continue
        if isinstance(value, str) and not value.strip():
            continue
        if isinstance(value, list) and not value:
            continue
        if name == "estimated_cost_usd" and isinstance(value, (int, float)) and value <= 0:
            continue
        present += 1
    return present


def _score_completeness(extraction: ExtractionResult, validation: ValidationResult) -> TriageFactor:
    if validation.status == ValidationStatus.READY:
        return TriageFactor(
            factor="completeness",
            points=30,
            detail="All mandatory fields present",
        )
    present = _count_present_mandatory(extraction)
    # Incomplete path: 10 × (present_mandatory / 5) — keeps incomplete scores low
    points = int(round(10 * (present / len(MANDATORY_FIELDS))))
    return TriageFactor(
        factor="completeness",
        points=points,
        detail=f"{present}/{len(MANDATORY_FIELDS)} mandatory fields present",
    )


def _score_financial(extraction: ExtractionResult) -> TriageFactor:
    points = 0
    details: list[str] = []
    cost = extraction.estimated_cost_usd.value
    if isinstance(cost, (int, float)) and cost > 0:
        points += 20
        details.append(f"estimated_cost_usd={cost}")
    if extraction.benefit_summary.value:
        points += 5
        details.append("benefit_summary present")
    return TriageFactor(
        factor="financial_clarity",
        points=points,
        detail="; ".join(details) if details else "No financial signal",
    )


def _score_strategy(extraction: ExtractionResult) -> TriageFactor:
    objective = extraction.strategic_objective.value
    if not objective:
        return TriageFactor(
            factor="strategic_alignment",
            points=0,
            detail="No strategic objective extracted",
        )
    if any(theme.lower() == str(objective).lower() for theme in STRATEGIC_THEMES):
        return TriageFactor(
            factor="strategic_alignment",
            points=20,
            detail=f"Matched catalogue theme: {objective}",
        )
    return TriageFactor(
        factor="strategic_alignment",
        points=10,
        detail=f"Free-text objective only: {objective}",
    )


def _score_resources(extraction: ExtractionResult) -> TriageFactor:
    roles = extraction.resource_roles.value or []
    if not isinstance(roles, list):
        roles = []
    if len(roles) >= 2:
        return TriageFactor(
            factor="resource_specificity",
            points=15,
            detail=f"{len(roles)} roles: {', '.join(roles)}",
        )
    if len(roles) == 1:
        return TriageFactor(
            factor="resource_specificity",
            points=8,
            detail=f"1 role: {roles[0]}",
        )
    return TriageFactor(
        factor="resource_specificity",
        points=0,
        detail="No resource roles extracted",
    )


def _score_schedule(extraction: ExtractionResult) -> TriageFactor:
    if extraction.requested_start.value:
        return TriageFactor(
            factor="schedule_signal",
            points=10,
            detail=f"requested_start={extraction.requested_start.value}",
        )
    return TriageFactor(
        factor="schedule_signal",
        points=0,
        detail="No requested start date",
    )


def _band_and_cap(
    score: int, validation: ValidationResult
) -> tuple[int, TriageBand, str]:
    if validation.status == ValidationStatus.INCOMPLETE:
        capped = min(score, 49)
        return (
            capped,
            TriageBand.NEEDS_ENRICHMENT,
            "Return checklist of missing fields to requester",
        )

    if score >= 75:
        return (
            score,
            TriageBand.FAST_TRACK,
            "Prep Clarity Idea draft; schedule capacity check this week",
        )
    if score >= 50:
        return (
            score,
            TriageBand.STANDARD_REVIEW,
            "Assign PMO analyst for Standard Review within 5 business days",
        )
    return (
        score,
        TriageBand.NEEDS_ENRICHMENT,
        "Return checklist of missing fields to requester",
    )


def score_demand(extraction: ExtractionResult, validation: ValidationResult) -> TriageResult:
    rationale = [
        _score_completeness(extraction, validation),
        _score_financial(extraction),
        _score_strategy(extraction),
        _score_resources(extraction),
        _score_schedule(extraction),
    ]
    raw_score = min(100, sum(item.points for item in rationale))
    score, band, next_step = _band_and_cap(raw_score, validation)
    return TriageResult(
        score=score,
        band=band,
        rationale=rationale,
        recommended_next_step=next_step,
    )
