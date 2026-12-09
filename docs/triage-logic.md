# Triage & Prioritisation Logic (1-Pager)

## Purpose

Convert an unstructured demand into an **explainable** triage outcome so the APAC Portfolio Office can queue analyst effort. The score is a decision-support signal — not an automated investment approval.

## Inputs

| Input | Source |
|---|---|
| Extracted metadata | NLP / heuristic extractor |
| Validation status | Completeness gate (`ready` / `incomplete`) |
| Soft warnings | Recommended-field gaps |

## Scoring Model (0–100)

Points are additive. Cap at 100 before band assignment.

| Factor | Max pts | Rule |
|---|---:|---|
| **Completeness** | 30 | `ready` → 30; else `10 × (present_mandatory / 5)` |
| **Financial clarity** | 25 | Cost present and > 0 → 20; plus benefit text present → +5 |
| **Strategic alignment** | 20 | Known strategic theme match → 20; free-text objective only → 10; none → 0 |
| **Resource specificity** | 15 | ≥2 named roles → 15; 1 role → 8; none → 0 |
| **Schedule signal** | 10 | Requested start present → 10; else 0 |

### Strategic theme catalogue (MVP)

Matched case-insensitively against demand text / extracted objective:

- Digital Transformation  
- Cyber Resilience  
- Customer Experience  
- Operational Excellence  
- Regulatory & Compliance  
- Data & Analytics  

## Band Assignment

| Band | Condition |
|---|---|
| **Needs Enrichment** | `validation.status = incomplete` **or** score ≤ 49 |
| **Standard Review** | `validation.status = ready` and score 50–74 |
| **Fast-Track** | `validation.status = ready` and score ≥ 75 |

**Hard rule:** incomplete demands never Fast-Track, even if heuristics over-score. Score is capped at 49 when incomplete.

## Output Contract

```json
{
  "score": 72,
  "band": "Standard Review",
  "rationale": [
    {"factor": "completeness", "points": 30, "detail": "All mandatory fields present"},
    {"factor": "financial_clarity", "points": 20, "detail": "estimated_cost_usd=250000"}
  ],
  "recommended_next_step": "Assign PMO analyst for Standard Review within 5 business days"
}
```

## Recommended Next Steps by Band

| Band | Next step |
|---|---|
| Fast-Track | Prep Clarity Idea draft; schedule capacity check this week |
| Standard Review | Assign PMO analyst within 5 business days |
| Needs Enrichment | Return checklist of missing fields to requester |

## Why this model (Tech Lead rationale)

1. **Explainable** — panel and PMO can audit every point.  
2. **Deterministic** — same input → same score (demo-safe, no LLM lottery).  
3. **Portfolio-shaped** — rewards financial forecast, strategy link, and resource honesty — the exact gaps called out in the brief.  
4. **Extensible** — weights and theme catalogue can move to config / Clarity lookup tables without changing the API contract.
