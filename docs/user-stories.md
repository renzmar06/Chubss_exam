# Product Backlog — AI Demand Intake Plugin

**Scope:** Core intake journey from free-text demand → validated Clarity-ready payload.  
**Depth choice:** Five stories covering submit → extract → validate → triage → review/export. Out of scope for this MVP: SSO, Clarity write-back, multi-language NLP models, and workflow approvals.

---

## US-01 — Submit Unstructured Demand

**As a** business requester  
**I want** to submit a demand in natural language  
**So that** I do not need to fill Clarity forms with incomplete or guessed fields

### Acceptance Criteria

```gherkin
Feature: Submit unstructured demand

  Scenario: Accept free-text demand for processing
    Given the intake API is available
    When a requester POSTs a demand body with non-empty "raw_text"
    Then the system returns HTTP 200
    And the response includes a generated "intake_id"
    And the response includes extraction, validation, triage, and clarity_payload sections

  Scenario: Reject empty demand
    Given the intake API is available
    When a requester POSTs a demand body with blank or whitespace-only "raw_text"
    Then the system returns HTTP 422
    And the error indicates "raw_text" is required
```

---

## US-02 — Extract Portfolio Metadata

**As a** Portfolio Office analyst  
**I want** structured metadata extracted from free text  
**So that** missing forecasts, resources, and alignment signals are surfaced early

### Acceptance Criteria

```gherkin
Feature: Extract portfolio metadata

  Scenario: Extract core fields from a complete narrative
    Given a demand that mentions title, cost, resources, business unit, and strategic theme
    When the demand is processed
    Then extraction includes:
      | field                 | constraint              |
      | title                 | non-empty string        |
      | description           | non-empty string        |
      | business_unit         | string or null          |
      | strategic_objective   | string or null          |
      | estimated_cost_usd    | number or null          |
      | resource_roles        | list (may be empty)     |
      | requested_start       | ISO date or null        |
      | benefit_summary       | string or null          |
    And each extracted field includes a confidence score between 0 and 1

  Scenario: Partial extraction is still returned
    Given a demand that only describes a problem with no numbers or dates
    When the demand is processed
    Then available fields are populated
    And missing financial and resource fields are null or empty
    And confidence scores reflect uncertainty
```

---

## US-03 — Validate Required Clarity Fields

**As a** PMO Lead  
**I want** incomplete demands flagged before triage scoring  
**So that** Clarity is not polluted with unusable Ideas

### Acceptance Criteria

```gherkin
Feature: Validate required Clarity fields

  Scenario: Completeness gate for Clarity-ready payload
    Given an extracted demand
    When validation runs
    Then the following fields are treated as mandatory for "ready":
      | title               |
      | description         |
      | business_unit       |
      | estimated_cost_usd  |
      | strategic_objective |
    And validation.status is "ready" only if all mandatory fields are present
    And validation.status is "incomplete" if any mandatory field is missing
    And validation.missing_fields lists every absent mandatory field

  Scenario: Soft warnings for recommended fields
    Given a demand missing resource roles or requested start
    When validation runs
    Then validation.warnings includes recommended-but-optional gaps
    And recommended gaps alone do not force status "incomplete"
```

---

## US-04 — Apply Triage Scoring

**As a** Head of Portfolio Management  
**I want** an explainable triage score and band  
**So that** the office can prioritise analyst review queue without opaque AI ranking

### Acceptance Criteria

```gherkin
Feature: Apply triage scoring

  Scenario: Score a demand using transparent factors
    Given a validated extraction result
    When triage scoring runs
    Then triage.score is an integer from 0 to 100
    And triage.band is one of "Fast-Track", "Standard Review", "Needs Enrichment"
    And triage.rationale lists the contributing factors with points awarded
    And scoring uses only documented factors from triage-logic.md

  Scenario: Incomplete demands cannot Fast-Track
    Given validation.status is "incomplete"
    When triage scoring runs
    Then triage.band is "Needs Enrichment"
    And triage.score is capped at 49
```

---

## US-05 — Review Structured Clarity Payload in UI

**As a** Portfolio analyst  
**I want** a lightweight UI to paste demand text and inspect the structured result  
**So that** I can confirm the plugin output before any Clarity hand-off

### Acceptance Criteria

```gherkin
Feature: Review structured Clarity payload in UI

  Scenario: Analyst processes text from the web component
    Given the frontend is served locally
    When the analyst pastes demand text and clicks Process
    Then the UI displays extraction summary, validation status, triage band/score
    And the UI displays the Clarity-compliant JSON payload
    And the analyst can copy the JSON payload to clipboard

  Scenario: Backend unavailable is surfaced clearly
    Given the backend is not reachable
    When the analyst clicks Process
    Then the UI shows a non-technical error message
    And no partial Clarity payload is presented as success
```

---

## Explicit Non-Goals (MVP)

- Writing directly to Broadcom Clarity PPM
- Authentication / entitlement model
- Training or fine-tuning an LLM
- Multi-request batch upload
- Permanent persistence beyond in-memory intake IDs
