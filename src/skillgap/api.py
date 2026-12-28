from __future__ import annotations

import os
from dataclasses import asdict
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from skillgap.analyzer import analyze_gap, load_catalog

DEFAULT_CATALOG_PATH = Path(__file__).resolve().parents[2] / "data" / "sample_skills.json"
STATIC_DIR = Path(__file__).resolve().parent / "static"

app = FastAPI(title="SkillGap", version="0.1.0")


class AnalyzeRequest(BaseModel):
    role: str = Field(..., min_length=1)
    skills: list[str] = Field(default_factory=list)


class AnalyzeResponse(BaseModel):
    role: str
    matched: list[str]
    missing: list[str]
    learning_order: list[str]
    unknown: list[str]


def _get_catalog() -> dict:
    catalog_path = Path(os.environ.get("SKILLGAP_CATALOG_PATH", DEFAULT_CATALOG_PATH))
    if not catalog_path.exists():
        raise HTTPException(status_code=500, detail=f"Catalog file not found: {catalog_path}")
    return load_catalog(catalog_path)


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/roles")
def list_roles() -> dict[str, list[str]]:
    catalog = _get_catalog()
    return {"roles": sorted(catalog.get("roles", {}).keys())}


@app.post("/analyze", response_model=AnalyzeResponse)
def analyze(payload: AnalyzeRequest) -> AnalyzeResponse:
    catalog = _get_catalog()
    try:
        report = analyze_gap(user_skills=payload.skills, role=payload.role, catalog=catalog)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=f"Unknown role: {payload.role}") from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return AnalyzeResponse(**asdict(report))