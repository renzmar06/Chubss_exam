"""Heuristic natural-language extractor for portfolio demand metadata.

Design choice: deterministic, offline-safe heuristics so the panel can run the
MVP without API keys. Patterns are intentionally transparent and replaceable
with an LLM adapter behind the same ExtractionResult contract.
"""

from __future__ import annotations

import re
from datetime import date
from typing import Optional

from dateutil import parser as date_parser

from app.models import ExtractionResult, FieldExtraction

STRATEGIC_THEMES = [
    "Digital Transformation",
    "Cyber Resilience",
    "Customer Experience",
    "Operational Excellence",
    "Regulatory & Compliance",
    "Data & Analytics",
]

BUSINESS_UNITS = [
    "Claims",
    "Underwriting",
    "Finance",
    "IT",
    "Operations",
    "Actuarial",
    "Distribution",
    "HR",
    "Legal",
    "Risk",
    "Customer Service",
    "APAC Portfolio Office",
]

ROLE_PATTERNS = [
    r"project\s+manager",
    r"business\s+analyst",
    r"solution\s+architect",
    r"software\s+engineer",
    r"data\s+engineer",
    r"data\s+scientist",
    r"devops\s+engineer",
    r"qa\s+engineer",
    r"scrum\s+master",
    r"product\s+owner",
    r"security\s+engineer",
    r"ux\s+designer",
    r"cloud\s+engineer",
    r"\bdevelopers?\b",
    r"\banalysts?\b",
    r"\barchitects?\b",
]

COST_PATTERNS = [
    # $250,000 / USD 250k / 250000 USD / budget of 1.2 million
    r"(?:usd|us\$|\$)\s*([0-9]{1,3}(?:,[0-9]{3})*(?:\.[0-9]+)?)\s*(k|m|million|thousand)?",
    r"([0-9]{1,3}(?:,[0-9]{3})*(?:\.[0-9]+)?)\s*(k|m|million|thousand)?\s*(?:usd|dollars|\$)",
    r"(?:budget|cost|estimate|forecast|investment)\s*(?:of|is|:)?\s*(?:usd|us\$|\$)?\s*([0-9]{1,3}(?:,[0-9]{3})*(?:\.[0-9]+)?)\s*(k|m|million|thousand)?",
]

DATE_PATTERNS = [
    r"(?:start(?:ing)?|kick[\s-]?off|begin(?:ning)?|go[\s-]?live|by)\s*(?:on|in|:)?\s*"
    r"((?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|jul(?:y)?|"
    r"aug(?:ust)?|sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)"
    r"[\s\-/,]*\d{1,4}(?:[\s\-/,]+\d{1,4})?)",
    r"(?:start(?:ing)?|kick[\s-]?off|begin(?:ning)?|by)\s*(?:on|in|:)?\s*(\d{4}-\d{2}-\d{2})",
    r"(?:start(?:ing)?|kick[\s-]?off|begin(?:ning)?|by)\s*(?:on|in|:)?\s*(\d{1,2}[/\-]\d{1,2}[/\-]\d{2,4})",
]

PRIORITY_KEYWORDS = {
    "critical": ["critical", "sev-1", "sev1", "blocker", "urgent regulatory"],
    "high": ["urgent", "high priority", "asap", "time-sensitive", "board-mandated"],
    "low": ["nice to have", "low priority", "whenever", "backlog"],
}


def _scale_amount(raw: str, suffix: Optional[str]) -> float:
    amount = float(raw.replace(",", ""))
    if not suffix:
        return amount
    suffix = suffix.lower()
    if suffix in {"k", "thousand"}:
        return amount * 1_000
    if suffix in {"m", "million"}:
        return amount * 1_000_000
    return amount


def _first_sentence(text: str) -> str:
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    return parts[0].strip() if parts else text.strip()


def _extract_title(text: str) -> FieldExtraction:
    titled = re.search(
        r"(?:demand|initiative|project|request)\s*(?:title|name)?\s*[:\-]\s*(.+)",
        text,
        re.IGNORECASE,
    )
    if titled:
        title = titled.group(1).splitlines()[0].strip(" .")
        return FieldExtraction(value=title[:120], confidence=0.9, evidence=titled.group(0)[:160])

    first = _first_sentence(text)
    # Prefer a compact imperative / noun phrase from the opening line
    title = first[:100].rstrip(" .,;:")
    confidence = 0.7 if len(title.split()) <= 14 else 0.55
    return FieldExtraction(value=title, confidence=confidence, evidence=first[:160])


def _extract_cost(text: str) -> FieldExtraction:
    for pattern in COST_PATTERNS:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            groups = [g for g in match.groups() if g is not None]
            if not groups:
                continue
            raw = groups[0]
            suffix = groups[1] if len(groups) > 1 else None
            # Heuristic: if first group looks like a word suffix, skip
            if not re.match(r"^[0-9]", raw):
                continue
            value = _scale_amount(raw, suffix)
            if value > 0:
                return FieldExtraction(
                    value=round(value, 2),
                    confidence=0.85,
                    evidence=match.group(0)[:160],
                )
    return FieldExtraction(value=None, confidence=0.1, evidence=None)


def _extract_business_unit(text: str) -> FieldExtraction:
    # Explicit label
    labeled = re.search(
        r"(?:business\s+unit|bu|department|division)\s*[:\-]\s*([A-Za-z &/]+)",
        text,
        re.IGNORECASE,
    )
    if labeled:
        candidate = labeled.group(1).strip()
        for bu in BUSINESS_UNITS:
            if bu.lower() in candidate.lower():
                return FieldExtraction(value=bu, confidence=0.92, evidence=labeled.group(0)[:160])
        return FieldExtraction(value=candidate.title(), confidence=0.7, evidence=labeled.group(0)[:160])

    lower = text.lower()
    for bu in BUSINESS_UNITS:
        if re.search(rf"\b{re.escape(bu.lower())}\b", lower):
            return FieldExtraction(value=bu, confidence=0.75, evidence=bu)
    return FieldExtraction(value=None, confidence=0.1, evidence=None)


def _extract_strategic_objective(text: str) -> FieldExtraction:
    labeled = re.search(
        r"(?:strategic\s+(?:objective|theme|alignment|pillar)|align(?:s|ed)?\s+to)\s*[:\-]?\s*([^\n.]+)",
        text,
        re.IGNORECASE,
    )
    lower = text.lower()
    for theme in STRATEGIC_THEMES:
        if theme.lower() in lower:
            return FieldExtraction(value=theme, confidence=0.9, evidence=theme)
    if labeled:
        value = labeled.group(1).strip()[:120]
        return FieldExtraction(value=value, confidence=0.65, evidence=labeled.group(0)[:160])
    return FieldExtraction(value=None, confidence=0.1, evidence=None)


def _extract_roles(text: str) -> FieldExtraction:
    found: list[str] = []
    evidences: list[str] = []
    for pattern in ROLE_PATTERNS:
        for match in re.finditer(pattern, text, re.IGNORECASE):
            role = re.sub(r"\s+", " ", match.group(0)).strip().title()
            role = role.replace("Developers", "Developer").replace("Analysts", "Analyst").replace(
                "Architects", "Architect"
            )
            if role not in found:
                found.append(role)
                evidences.append(match.group(0))
    confidence = 0.85 if len(found) >= 2 else 0.7 if found else 0.15
    return FieldExtraction(
        value=found,
        confidence=confidence,
        evidence="; ".join(evidences[:4]) if evidences else None,
    )


def _extract_start_date(text: str) -> FieldExtraction:
    for pattern in DATE_PATTERNS:
        match = re.search(pattern, text, re.IGNORECASE)
        if not match:
            continue
        raw = match.group(1)
        try:
            parsed = date_parser.parse(raw, fuzzy=True, default=date(date.today().year, 1, 1))
            return FieldExtraction(
                value=parsed.date().isoformat(),
                confidence=0.8,
                evidence=match.group(0)[:160],
            )
        except (ValueError, OverflowError, TypeError):
            continue
    return FieldExtraction(value=None, confidence=0.1, evidence=None)


def _extract_benefit(text: str) -> FieldExtraction:
    match = re.search(
        r"(?:benefit|value|outcome|roi|will\s+deliver)\s*[:\-]?\s*([^\n]+)",
        text,
        re.IGNORECASE,
    )
    if match:
        value = match.group(1).strip()[:240]
        return FieldExtraction(value=value, confidence=0.7, evidence=match.group(0)[:160])
    # Fallback: last sentence often carries outcome language
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    if len(sentences) >= 2:
        last = sentences[-1].strip()
        if any(k in last.lower() for k in ("reduce", "improve", "increase", "save", "enable")):
            return FieldExtraction(value=last[:240], confidence=0.55, evidence=last[:160])
    return FieldExtraction(value=None, confidence=0.1, evidence=None)


def _extract_priority_hint(text: str) -> FieldExtraction:
    lower = text.lower()
    for level, keywords in PRIORITY_KEYWORDS.items():
        for kw in keywords:
            if kw in lower:
                return FieldExtraction(value=level, confidence=0.75, evidence=kw)
    return FieldExtraction(value="medium", confidence=0.4, evidence="default")


def extract_demand_metadata(raw_text: str) -> ExtractionResult:
    """Extract portfolio metadata from free-text demand narrative."""
    text = raw_text.strip()
    description = FieldExtraction(
        value=text if len(text) <= 2000 else text[:1997] + "...",
        confidence=1.0,
        evidence="raw_text",
    )
    return ExtractionResult(
        title=_extract_title(text),
        description=description,
        business_unit=_extract_business_unit(text),
        strategic_objective=_extract_strategic_objective(text),
        estimated_cost_usd=_extract_cost(text),
        resource_roles=_extract_roles(text),
        requested_start=_extract_start_date(text),
        benefit_summary=_extract_benefit(text),
        priority_hint=_extract_priority_hint(text),
    )
