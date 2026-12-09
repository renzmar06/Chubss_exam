# Chubb APAC — AI Demand Intake Plugin (Take-Home MVP)

Local prototype of an **AI-native PPM demand intake plugin** for the APAC IT Portfolio Office. It turns unstructured natural-language demand into a validated, triage-scored, **Clarity-shaped JSON payload**, with a lightweight Web Component UI for analyst review.

Built for the *AI-Native PPM Tech Lead* take-home: depth over sprawl — five sharp stories, explainable triage, runnable plugin, UI, and AI working journal.

---

## Panel orientation (what is where)

| Artefact | Path |
|---|---|
| User stories + Gherkin AC | [`docs/user-stories.md`](docs/user-stories.md) |
| Triage / prioritisation 1-pager | [`docs/triage-logic.md`](docs/triage-logic.md) |
| Process map | [`docs/process-map.md`](docs/process-map.md) |
| AI working journal | [`docs/AI_WORKING_JOURNAL.md`](docs/AI_WORKING_JOURNAL.md) |
| AI prompt log | [`docs/AI_PROMPT_LOG.md`](docs/AI_PROMPT_LOG.md) |
| Backend API | [`backend/app/`](backend/app/) |
| OpenAPI contract | [`backend/openapi.yaml`](backend/openapi.yaml) (+ live at `/docs`) |
| Web Component UI | [`frontend/`](frontend/) |
| Sample demands | [`samples/`](samples/) |
| UI screenshots | [`docs/screenshots/`](docs/screenshots/) |

---

## Screenshots

### 1. Intake form (Web Component)

Paste unstructured demand text, or load the complete / incomplete samples.

![AI Demand Intake Plugin — intake form](docs/screenshots/01-intake-form.png)

### 2. Triage & validation

Explainable score, band (Fast-Track / Standard Review / Needs Enrichment), and Clarity readiness gate.

![Triage score and validation status](docs/screenshots/02-triage-validation.png)

### 3. Extraction & Clarity payload

Field-level extraction with confidence, plus Clarity-shaped JSON ready to copy for hand-off.

![Extraction table and Clarity JSON payload](docs/screenshots/03-extraction-clarity-payload.png)

---

## Quick start

### Prerequisites

- Python 3.10+
- pip

### Install & run

```bash
cd backend
python -m venv .venv

# Windows PowerShell
.\.venv\Scripts\Activate.ps1

# macOS / Linux
# source .venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Open:

- UI: http://127.0.0.1:8000/
- Swagger / OpenAPI: http://127.0.0.1:8000/docs
- Health: http://127.0.0.1:8000/health

### Example API call

```bash
curl -X POST http://127.0.0.1:8000/api/v1/intake ^
  -H "Content-Type: application/json" ^
  -d "{\"raw_text\": \"Claims needs STP automation. Budget USD 450000. Aligns to Digital Transformation. Need Project Manager and Business Analyst. Start 15 March 2026.\"}"
```

### Tests

```bash
cd backend
pytest -q
```

---

## What the plugin does

```
raw NL demand
    → extract portfolio metadata (+ confidence)
    → validate mandatory Clarity fields
    → score triage (0–100) with rationale
    → emit Clarity-shaped Idea/Demand JSON
```

**Design stance (Tech Lead):** extraction is **deterministic heuristics** for a demo-safe, offline MVP. The same `ExtractionResult` contract can later host an LLM adapter without changing the API or UI. Triage is intentionally explainable — no black-box ranking.

---

## Clarity payload (hand-off shape)

The MVP does **not** write to Broadcom Clarity. It returns a payload with common Idea/Demand fields (`name`, `code`, `description`, `status`, `priority`, `business_unit`, `strategic_alignment`, `estimated_cost`, `schedule_start`, `resource_roles`, plus triage metadata in `custom_attributes`) ready for a future Clarity REST adapter.

---

## Suggested 15-minute panel narrative

1. **Problem** — manual Clarity intake: missing forecasts, vague resources, weak strategic link.  
2. **Approach** — discovery-to-MVP: five stories, deterministic extract→validate→triage→map pipeline, Web Component review UI.  
3. **Headline artefacts** — live demo (complete vs incomplete sample), triage 1-pager, Gherkin stories.  
4. **Decisions** — heuristics over live LLM for local reproducibility; incomplete never Fast-Tracks; Clarity write-back deferred.  
5. **AI working process** — see journal: what was accepted, challenged, overridden.

---

## Time-box trade-offs (explicit)

| In scope | Deferred |
|---|---|
| NL intake API + OpenAPI | Clarity OAuth / write-back |
| Completeness gate + triage bands | AuthN/Z, audit store |
| Vanilla Web Component UI | Multi-language LLM extraction |
| Five stories + process map + journal | Batch upload, workflow engine |
