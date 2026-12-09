# AI Prompt Log

**Tool:** Cursor (agentic coding assistant)  
**Project:** Chubb APAC AI Demand Intake Plugin — Tech Lead take-home  
**Date:** 9 December 2026  

Chronological record of prompts used to create the submission. For each substantive step: the prompt, what the AI produced, and whether it was **accepted**, **challenged**, or **overridden**.

System/status notifications (e.g. “briefly inform the user about the task result…”) are omitted — they are harness noise, not product prompts.

---

## Prompt 1 — Kick-off / brief framing

**Who:** Candidate → Cursor  

```text
@V1_Chubb_APAC_Take-Home_Assessment_Tech Lead PPM_Final.pdf

Read carefully and make the examination based on what they expected.
I am apply for a software tech lead position.
```

**AI outcome:** Parsed the 2-page brief; scoped four deliverables + process map; proposed FastAPI + vanilla Web Component + five Gherkin stories + triage 1-pager + AI journal.

| Decision | Detail |
|---|---|
| Accepted | Map 1:1 to brief deliverables; depth over sprawl; local runnable MVP |
| Challenged | Building a live Clarity connector / auth / LLM dependency for the demo |
| Overrode | Keep extraction deterministic (heuristics) so the panel needs no API keys |

---

## Prompt 2 — (Implicit working prompts while building)

After Prompt 1, Cursor was steered through the discovery-to-MVP build. The following were the effective working prompts used to generate each artefact (agent tasking inside the same Cursor session).

### 2a — Product & business logic

```text
Create five user stories with Gherkin acceptance criteria covering the core
intake journey (submit → extract → validate → triage → UI review).
Also write a one-page triage/prioritisation logic summary and a simple process map.
Prefer sharp AC over a large backlog. Incomplete demands must never Fast-Track.
```

**Produced:** `docs/user-stories.md`, `docs/triage-logic.md`, `docs/process-map.md`

| Decision | Detail |
|---|---|
| Accepted | Five-story spine; Gherkin as test oracles; explainable score factors |
| Challenged | Scoring that over-weighted urgency keywords |
| Overrode | Score on completeness, financial clarity, strategic match, resources, schedule |

### 2b — Executable plugin backend

```text
Build a locally runnable FastAPI backend that:
- accepts natural-language demand text
- extracts portfolio metadata with confidence
- validates mandatory Clarity fields
- applies deterministic triage scoring
- returns a Clarity-shaped JSON payload
Include OpenAPI (YAML + /docs), README run instructions, and smoke tests.
No external LLM API keys required for the demo path.
```

**Produced:** `backend/app/*`, `backend/openapi.yaml`, `backend/tests/test_intake.py`, samples

| Decision | Detail |
|---|---|
| Accepted | Service boundaries: extract → validate → triage → clarity_mapper |
| Challenged | Calling a hosted LLM from the MVP path |
| Overrode | Heuristic extractor behind the same `ExtractionResult` contract |

### 2c — Frontend Web Component

```text
Create a lightweight standalone UI using standard Web Components (vanilla JS).
User can paste demand text, process via the API, and view extraction, validation,
triage band/score, and Clarity JSON (with copy). Include complete and incomplete samples.
Prefer zero-build over React/Vite.
```

**Produced:** `frontend/index.html`, `frontend/demand-intake.js`, `frontend/styles.css`  
Served by FastAPI at `/` + `/ui-assets`.

| Decision | Detail |
|---|---|
| Accepted | Shadow DOM custom element; sample loaders; copy JSON |
| Challenged | Scaffolding a full SPA |
| Overrode | Vanilla Web Component only; same-origin API when served by backend |

### 2d — AI working journal

```text
Write an AI working journal in markdown that shows how AI tooling was used to
generate the code and artefacts. Note what was accepted, challenged, and overridden.
Keep it honest and panel-ready for a Tech Lead discussion.
```

**Produced:** `docs/AI_WORKING_JOURNAL.md` (decision narrative)  
**This file:** `docs/AI_PROMPT_LOG.md` (raw / reconstructed prompt trail)

---

## Prompt 3 — Progress check

**Who:** Candidate → Cursor  

```text
What is the next step?
```

**AI outcome:** Confirmed artefacts complete; next steps = run locally, then zip/GitHub submit, then panel narrative.

| Decision | Detail |
|---|---|
| Accepted | Verification + packaging as remaining candidate actions |
| Challenged | N/A — process question |
| Overrode | N/A |

---

## Prompt 4 — Deliverable completeness gate

**Who:** Candidate → Cursor  

```text
Deliverables
• Product & Business Logic: User Stories with AC (Gherkin) + triage 1-pager
• Executable Plugin Backend: runnable API + Clarity JSON + OpenAPI + README
• Frontend Web Component: Lit or vanilla JS
• AI Working Journal: accepted / challenged / overridden

Is this all done?
```

**AI outcome:** Checklist mapped to paths; confirmed all four deliverables present; noted process map + tests as extras; packaging still candidate-side.

| Decision | Detail |
|---|---|
| Accepted | Treat brief bullets as the definition of done |
| Challenged | N/A |
| Overrode | N/A |

---

## Prompt 5 — Include prompt logs

**Who:** Candidate → Cursor  

```text
Include the AI prompt logs I used to create this
```

**AI outcome:** This file (`docs/AI_PROMPT_LOG.md`), linked from the journal and README index.

| Decision | Detail |
|---|---|
| Accepted | Separate chronological prompt log + keep journal for decisions |
| Challenged | Dumping harness/system messages as if they were product prompts |
| Overrode | Omit status-notification prompts; keep candidate + working build prompts |

---

## How to read this with the journal

| File | Purpose |
|---|---|
| `AI_PROMPT_LOG.md` (this file) | What was asked of the AI, in order |
| `AI_WORKING_JOURNAL.md` | Why outputs were accepted / challenged / overridden |

Panel tip: walk Prompt 1 → 2a–2d decisions in ~3 minutes, then demo the live UI.
