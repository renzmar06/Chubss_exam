"""Smoke tests for extraction, validation, triage, and API contract."""

from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app
from app.services.extractor import extract_demand_metadata
from app.services.triage import score_demand
from app.services.validator import validate_extraction

SAMPLES = Path(__file__).resolve().parents[2] / "samples"
client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_complete_demand_fast_or_standard():
    text = (SAMPLES / "complete_demand.txt").read_text(encoding="utf-8")
    response = client.post(
        "/api/v1/intake",
        json={
            "raw_text": text,
            "requester_name": "Aisha Rahman",
            "requester_email": "aisha.rahman@example.com",
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["validation"]["status"] == "ready"
    assert body["triage"]["band"] in {"Fast-Track", "Standard Review"}
    assert body["clarity_payload"]["business_unit"] == "Claims"
    assert body["clarity_payload"]["estimated_cost"] == 450000.0
    assert "Project Manager" in body["clarity_payload"]["resource_roles"]
    assert body["clarity_payload"]["strategic_alignment"] in {
        "Digital Transformation",
        "Operational Excellence",
    }


def test_incomplete_demand_needs_enrichment():
    text = (SAMPLES / "incomplete_demand.txt").read_text(encoding="utf-8")
    response = client.post("/api/v1/intake", json={"raw_text": text})
    assert response.status_code == 200
    body = response.json()
    assert body["validation"]["status"] == "incomplete"
    assert body["triage"]["band"] == "Needs Enrichment"
    assert body["triage"]["score"] <= 49
    assert len(body["validation"]["missing_fields"]) > 0


def test_blank_text_rejected():
    response = client.post("/api/v1/intake", json={"raw_text": "   "})
    assert response.status_code == 422


def test_triage_hard_cap_on_incomplete():
    extraction = extract_demand_metadata(
        "Underwriting wants cyber tooling. Budget USD 900000. Strategic objective: Cyber Resilience."
    )
    validation = validate_extraction(extraction)
    # Force incomplete path even if extraction is rich
    validation.status = validation.status.__class__("incomplete")
    validation.missing_fields = ["business_unit"]
    triage = score_demand(extraction, validation)
    assert triage.band.value == "Needs Enrichment"
    assert triage.score <= 49
