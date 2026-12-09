"""Completeness gate for Clarity-ready demand payloads."""

from __future__ import annotations

from app.models import ExtractionResult, ValidationResult, ValidationStatus

MANDATORY_FIELDS = (
    "title",
    "description",
    "business_unit",
    "estimated_cost_usd",
    "strategic_objective",
)

RECOMMENDED_FIELDS = (
    "resource_roles",
    "requested_start",
    "benefit_summary",
)


def _is_present(field_name: str, extraction: ExtractionResult) -> bool:
    field = getattr(extraction, field_name)
    value = field.value
    if value is None:
        return False
    if isinstance(value, str) and not value.strip():
        return False
    if isinstance(value, list) and len(value) == 0:
        return False
    if field_name == "estimated_cost_usd" and isinstance(value, (int, float)) and value <= 0:
        return False
    return True


def validate_extraction(extraction: ExtractionResult) -> ValidationResult:
    missing = [name for name in MANDATORY_FIELDS if not _is_present(name, extraction)]
    warnings: list[str] = []

    for name in RECOMMENDED_FIELDS:
        if not _is_present(name, extraction):
            warnings.append(f"Recommended field missing: {name}")

    # Low-confidence mandatory fields still count as present but warn
    for name in MANDATORY_FIELDS:
        field = getattr(extraction, name)
        if _is_present(name, extraction) and field.confidence < 0.5:
            warnings.append(f"Low confidence on {name} ({field.confidence:.2f})")

    status = ValidationStatus.READY if not missing else ValidationStatus.INCOMPLETE
    return ValidationResult(status=status, missing_fields=missing, warnings=warnings)
