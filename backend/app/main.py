"""ActionLens AI — FastAPI service.

Endpoints:
  GET  /health        status, backends, dataset size, CV scores
  POST /api/analyze   {transcript, meeting_date?, backend?} -> full analysis
  GET  /api/demo      analyse the bundled sprint-planning transcript
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from . import model as sk_model
from . import torch_model
from .pipeline import analyse, demo_transcript

app = FastAPI(title="ActionLens AI", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class AnalyzeRequest(BaseModel):
    transcript: str = Field(min_length=1, max_length=200_000)
    meeting_date: date | None = None
    backend: str = "sklearn"


@app.get("/health")
def health() -> dict:
    texts, _ = sk_model.load_labelled()
    torch_available = torch_model.load_torch() is not None
    return {
        "status": "ok",
        "service": "actionlens-ai",
        "labelled_utterances": len(texts),
        "classes": sk_model.CLASSES,
        "torch_model": "installed" if torch_available else "not installed",
    }


@app.post("/api/analyze")
def analyze(req: AnalyzeRequest) -> dict:
    if req.backend not in ("sklearn", "torch"):
        raise HTTPException(status_code=400, detail="backend must be sklearn or torch")
    return analyse(req.transcript, meeting_date=req.meeting_date, backend=req.backend)


@app.get("/api/demo")
def demo(backend: str = "sklearn") -> dict:
    if backend not in ("sklearn", "torch"):
        raise HTTPException(status_code=400, detail="backend must be sklearn or torch")
    result = analyse(
        demo_transcript(), meeting_date=date(2026, 12, 9), backend=backend
    )
    result["demo"] = True
    return result
