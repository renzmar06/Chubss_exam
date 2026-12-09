# Process Map — Demand Intake → Clarity-Ready Payload

```
┌─────────────────┐
│  Requester      │
│  free-text      │
│  demand         │
└────────┬────────┘
         │  POST /api/v1/intake
         ▼
┌─────────────────┐
│  1. Ingest      │  Generate intake_id; retain raw_text + optional requester meta
└────────┬────────┘
         ▼
┌─────────────────┐
│  2. Extract     │  Heuristic/NLP parse → title, BU, cost, roles, strategy, dates
└────────┬────────┘
         ▼
┌─────────────────┐
│  3. Validate    │  Mandatory gate + soft warnings → ready | incomplete
└────────┬────────┘
         ▼
┌─────────────────┐
│  4. Triage      │  Deterministic score 0–100 → Fast-Track | Standard | Enrichment
└────────┬────────┘
         ▼
┌─────────────────┐
│  5. Map         │  Build Clarity-compliant Idea/Demand JSON payload
└────────┬────────┘
         ▼
┌─────────────────┐
│  Analyst UI     │  Review extraction / triage / copy JSON for Clarity hand-off
└─────────────────┘
```

## Swimlanes (as-is vs to-be)

| Step | As-is (manual Clarity) | To-be (this plugin) |
|---|---|---|
| Capture | Email / form with uneven quality | Single NL intake |
| Structure | Analyst re-keys into Clarity | Auto-extract + confidence |
| Gate | Ad-hoc chase for forecasts | Explicit missing-field list |
| Prioritise | Informal queue | Scored band + rationale |
| Hand-off | Manual Idea create | Copy Clarity-shaped JSON (MVP); API write later |

## Decision points

1. **Incomplete?** → band forced to Needs Enrichment; return checklist.  
2. **Fast-Track?** → only if ready + score ≥ 75.  
3. **Write to Clarity?** → out of MVP; payload is the contract for a future adapter.
