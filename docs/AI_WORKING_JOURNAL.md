# AI Working Journal

**Candidate role:** Software Tech Lead (AI-Native PPM)  
**Tooling:** Cursor (agentic coding assistant) as primary interface  
**Session intent:** Discovery-to-MVP for AI Demand Intake Plugin within a 2–3 hour depth-vs-breadth trade-off  
**Date:** 9 December 2026

This journal records prompts/outcomes at decision level — what I **accepted**, **challenged**, and **overrode**. It is the audit trail the brief asked for.

**Companion file:** chronological prompt text lives in [`AI_PROMPT_LOG.md`](AI_PROMPT_LOG.md) (candidate prompts + working build prompts used inside Cursor).

---

## 1. Framing the brief (accepted)

**Prompt / ask:** Read the Chubb APAC take-home PDF and produce the examination artefacts they expect for a software tech lead submission.

**AI proposed:** Full delivery set matching the four bullet deliverables — stories, runnable backend, web component, journal — plus a process map.

**Accepted:** Scope map exactly to the brief’s deliverables; prefer five sharp stories over sprawling docs; keep the demo locally runnable without API keys.

**Challenged:** Temptation to over-build (real Clarity connector, auth, LLM fine-tuning). Brief explicitly scores a well-rounded hybrid higher than an over-engineered script with weak business logic.

**Override:** Added a one-page process map even though not named as a separate deliverable — the brief’s “defensible process map” preference justified it.

---

## 2. Product artefacts first (accepted with edits)

**Ask:** Draft five user stories with Gherkin AC covering the core intake journey, plus triage logic 1-pager.

**AI draft included:** Submit → Extract → Validate → Triage → UI review; mandatory field gate; Fast-Track / Standard / Enrichment bands.

**Accepted:**
- Five-story spine as the product contract.
- Gherkin scenarios that double as test oracles.
- Incomplete demands hard-blocked from Fast-Track.

**Challenged:** Initial triage weight ideas that rewarded “urgency keywords” too heavily — that would game the score with emotive language and ignore the brief’s pain points (forecasts, resources, alignment).

**Override:** Rebuilt scoring around **completeness, financial clarity, strategic catalogue match, resource specificity, schedule signal** (see `triage-logic.md`). Urgency remains a Clarity priority hint only, not a triage points factory.

---

## 3. Backend architecture (accepted)

**Ask:** Implement a locally runnable API (FastAPI preferred) that returns Clarity-compliant JSON + OpenAPI contract.

**AI proposed:** FastAPI + Pydantic models; services for extract / validate / triage / clarity map; `/api/v1/intake` + `/health`; static OpenAPI YAML; CORS for UI.

**Accepted:** Clear service boundaries so a Tech Lead can defend replaceability (swap heuristic extractor for LLM without breaking contract).

**Challenged:** Early suggestion to call an external LLM for extraction in the MVP path.

**Override:** **Deterministic heuristics** for extraction. Rationale for panel:
1. Reproducible demo (same input → same output).  
2. No secrets / API keys in the zip.  
3. Explainability for PMO stakeholders.  
4. Contract still LLM-ready (`FieldExtraction` with confidence + evidence).

---

## 4. Extraction design (challenged then tightened)

**Ask:** Extract title, BU, cost, roles, strategy, dates, benefits from free text.

**AI first pass:** Broad regexes; some brittle cost parsing; title always = first sentence.

**Accepted:** Theme catalogue + BU lexicon aligned to insurance/PPM context; confidence + evidence on every field.

**Challenged:** Over-confident defaults (e.g., inventing a business unit). Fake completeness would sabotage the validation story.

**Override:** Missing fields stay `null` / empty with low confidence. Validation — not extraction — decides “ready”. Also added labeled patterns (`Business unit:`, `Budget forecast is USD…`) so well-formed requester text scores cleanly.

---

## 5. Clarity payload shape (accepted with caveat)

**Ask:** Return a Clarity-compliant JSON payload.

**AI proposed:** Idea/Demand-shaped fields (`name`, `code`, `description`, `status`, `priority`, `business_unit`, `strategic_alignment`, `estimated_cost`, `schedule_start`, etc.).

**Accepted:** Pragmatic subset suitable for hand-off / future adapter — enough for PMO to recognise Clarity vocabulary.

**Challenged:** Claiming full Broadcom REST schema fidelity without a live Clarity tenant.

**Override:** Documented as **Clarity-shaped hand-off**, not a certified XOG/REST write. `custom_attributes` carries intake diagnostics for the next engineering increment.

---

## 6. Frontend Web Component (accepted)

**Ask:** Lightweight standalone UI using standard Web Components (Lit or vanilla).

**AI proposed:** Vanilla `HTMLElement` + Shadow DOM composer; sample complete/incomplete loads; triage band, validation, extraction table, JSON copy.

**Accepted:** Zero-build vanilla component — panel can run with one `uvicorn` process; FastAPI serves `/` + `/ui-assets`.

**Challenged:** Scaffolding a React/Vite app — heavier than the brief’s “lightweight” ask and eats the time-box.

**Override:** No SPA framework. Same-origin `api-base=""` when served by backend to avoid CORS foot-guns in the demo path.

---

## 7. Tests & samples (accepted)

**Ask:** Prove the happy path and enrichment path.

**Accepted:** Sample corpora under `samples/`; pytest covering health, complete→ready, incomplete→Needs Enrichment + score cap, blank→422, incomplete hard-cap.

**Override:** Kept tests thin and behavioural — matching “2–3 hours focused work” rather than a large suite theatre.

---

## 8. What I refused from AI suggestions

| Suggestion | Why overridden |
|---|---|
| Persist intakes to SQLite | Out of MVP; adds ops noise for panel |
| JWT auth middleware | Not in brief; obscures core journey |
| Live Clarity write API | Needs tenant secrets; deferred deliberately |
| Purple “AI” gradient UI chrome | Distracts from PMO review task |
| Auto-generating 15+ user stories | Brief prefers five well-formed stories |

---

## 9. Working pattern as Tech Lead

1. **Lock the product contract** (stories + triage rules) before code.  
2. **Use AI for scaffolding velocity**, not for silent product decisions.  
3. **Challenge scoring / extraction** where explainability for Portfolio Office matters.  
4. **Keep a runnable golden path** — complete sample Fast/Standard; incomplete sample Enrichment.  
5. **Leave seams** (extractor interface, OpenAPI, Clarity mapper) for the real programme increment.

---

## 10. Demo script used while building

1. Start uvicorn → open `/`  
2. **Load complete sample** → Process → show band, score rationale, Clarity JSON  
3. **Load incomplete sample** → Process → show missing fields + Needs Enrichment cap  
4. Open `/docs` → show contract  
5. Point panel to `user-stories.md` + `triage-logic.md` + this journal

---

## 11. Residual risks / next increments (called out honestly)

- Heuristics will miss novel phrasings → plug LLM adapter behind `extract_demand_metadata`.  
- Strategic theme catalogue is static → replace with Clarity lookup.  
- No idempotent write-back → add Clarity OAuth client + dead-letter for failed posts.  
- No human-in-the-loop edit of extracted fields in UI → add inline field override before copy/export.
