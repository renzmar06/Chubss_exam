"""AI Demand Intake Plugin — FastAPI entrypoint."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.models import HealthResponse, IntakeRequest, IntakeResponse
from app.services.clarity_mapper import to_clarity_payload
from app.services.extractor import extract_demand_metadata
from app.services.triage import score_demand
from app.services.validator import validate_extraction

APP_VERSION = "1.0.0"
FRONTEND_DIR = Path(__file__).resolve().parents[2] / "frontend"

app = FastAPI(
    title="Chubb APAC AI Demand Intake Plugin",
    description=(
        "Processes natural-language portfolio demand requests, extracts and validates "
        "metadata, applies explainable triage scoring, and returns a Clarity-shaped JSON payload."
    ),
    version=APP_VERSION,
    contact={"name": "APAC IT Portfolio Office — Take-Home Prototype"},
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

if FRONTEND_DIR.exists():
    app.mount("/ui-assets", StaticFiles(directory=FRONTEND_DIR), name="ui-assets")


@app.get("/", include_in_schema=False)
def ui_index() -> FileResponse:
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/health", response_model=HealthResponse, tags=["ops"])
def health() -> HealthResponse:
    return HealthResponse(
        status="ok",
        service="ai-demand-intake-plugin",
        version=APP_VERSION,
    )


@app.post(
    "/api/v1/intake",
    response_model=IntakeResponse,
    tags=["intake"],
    summary="Process a natural-language demand request",
)
def process_intake(request: IntakeRequest) -> IntakeResponse:
    intake_id = uuid4()
    extraction = extract_demand_metadata(request.raw_text)
    validation = validate_extraction(extraction)
    triage = score_demand(extraction, validation)
    clarity_payload = to_clarity_payload(
        intake_id=str(intake_id),
        request=request,
        extraction=extraction,
        validation=validation,
        triage=triage,
    )
    return IntakeResponse(
        intake_id=intake_id,
        processed_at=datetime.now(timezone.utc),
        raw_text=request.raw_text,
        extraction=extraction,
        validation=validation,
        triage=triage,
        clarity_payload=clarity_payload,
    )
