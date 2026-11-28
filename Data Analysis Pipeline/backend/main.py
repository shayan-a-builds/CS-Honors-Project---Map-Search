from __future__ import annotations

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from backend.parser import (
    DatasetParseError,
    ParsedAStarGrid,
    ParsedJohnsonsGraph,
    parse_dataset_text,
)
from backend.schemas import AStarResponse, JohnsonsResponse
from backend.services import execute_astar_pipeline, execute_johnsons_pipeline

app = FastAPI(title="Shortest-Path Graph Analysis Pipeline", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


async def _read_utf8_file(file: UploadFile) -> tuple[str, str]:
    filename = file.filename or "dataset.txt"
    raw_bytes = await file.read()
    try:
        return filename, raw_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise HTTPException(
            status_code=400, detail=f"File '{filename}' must be UTF-8 plain text."
        ) from exc


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/v1/analyze", response_model=AStarResponse | JohnsonsResponse)
async def analyze_auto(file: UploadFile = File(...)) -> AStarResponse | JohnsonsResponse:
    filename, text = await _read_utf8_file(file)
    try:
        parsed = parse_dataset_text(text, expected_kind="auto")
    except DatasetParseError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    if isinstance(parsed, ParsedAStarGrid):
        return execute_astar_pipeline(parsed, filename)
    return execute_johnsons_pipeline(parsed, filename)


@app.post("/api/v1/analyze/astar", response_model=AStarResponse)
async def analyze_astar(file: UploadFile = File(...)) -> AStarResponse:
    filename, text = await _read_utf8_file(file)
    try:
        parsed = parse_dataset_text(text, expected_kind="astar")
    except DatasetParseError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    assert isinstance(parsed, ParsedAStarGrid)
    return execute_astar_pipeline(parsed, filename)


@app.post("/api/v1/analyze/johnsons", response_model=JohnsonsResponse)
async def analyze_johnsons(file: UploadFile = File(...)) -> JohnsonsResponse:
    filename, text = await _read_utf8_file(file)
    try:
        parsed = parse_dataset_text(text, expected_kind="johnsons")
    except DatasetParseError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    assert isinstance(parsed, ParsedJohnsonsGraph)
    return execute_johnsons_pipeline(parsed, filename)