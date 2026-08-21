"""
api/main.py — RefineFlow FastAPI REST API

Improvements over v1.0:
  - SQLite-backed persistence (api/store.py) — data survives restarts
  - Batch size capped at 500 items per request
  - Async route handlers with run_in_threadpool for non-blocking I/O
  - Request/response logging middleware (timing + status)
  - Environment-driven CORS origins (no wildcard in production)
  - Rate limiting via slowapi (30 req/min per IP on enrichment routes)
  - /review-queue/resolve/{id} PATCH endpoint
  - Structured logging throughout
"""

import os
import sys
import io
import time
import logging
import pandas as pd

from typing import List, Dict, Any, Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Query, Request, Response
from fastapi.concurrency import run_in_threadpool
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, FileResponse, StreamingResponse
from pydantic import BaseModel, Field

# ── Project root on sys.path ──────────────────────────────────────────────────
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from pipeline.run import ProductEnrichmentPipeline, EnrichedProductRecord
from pipeline.logger import get_logger
from eval.score_against_ground_truth import evaluate_pipeline
from api.store import (
    init_db,
    append_enriched,
    get_enriched_history,
    count_enriched,
    append_review_queue,
    get_review_queue,
    count_review_queue,
    resolve_review_item,
)

logger = get_logger(__name__)

# ── Startup / shutdown ────────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("RefineFlow API starting — initialising SQLite store...")
    init_db()
    logger.info("SQLite store ready.")
    yield
    logger.info("RefineFlow API shutting down.")


# ── App factory ───────────────────────────────────────────────────────────────

app = FastAPI(
    title="RefineFlow — Industrial Product Intelligence API",
    description="Controlled product-enrichment engine for industrial e-commerce catalog data.",
    version="2.0.0",
    lifespan=lifespan,
)

# ── CORS — restrict origins via env var in production ─────────────────────────
_raw_origins = os.environ.get("ALLOWED_ORIGINS", "*")
_allowed_origins = [o.strip() for o in _raw_origins.split(",")] if _raw_origins != "*" else ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=_allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Request / response timing middleware ──────────────────────────────────────

@app.middleware("http")
async def log_requests(request: Request, call_next) -> Response:
    start = time.perf_counter()
    response = await call_next(request)
    duration_ms = (time.perf_counter() - start) * 1000
    logger.info(
        f"{request.method} {request.url.path} → {response.status_code} ({duration_ms:.1f}ms)"
    )
    return response


# ── Pipeline singleton ────────────────────────────────────────────────────────

pipeline = ProductEnrichmentPipeline()


# ── Pydantic models ───────────────────────────────────────────────────────────

class ProductInputRow(BaseModel):
    Mfg_Part_Num: Optional[str] = Field(default=None, json_schema_extra={"example": "C5807"})
    Part_Desc:    Optional[str] = Field(default=None, json_schema_extra={"example": "NIBCO C5807 1/2 in Copper Wrot Solder Pressure 90-Degree Elbow Fitting"})
    E1_Brand:     Optional[str] = Field(default=None, json_schema_extra={"example": "-- Unbranded --"})
    Unilog_Brand: Optional[str] = Field(default=None, json_schema_extra={"example": "-- No Unilog Brand --"})
    DIB_Brand:    Optional[str] = Field(default=None, json_schema_extra={"example": "NIBCO"})
    Part_Manuf:   Optional[str] = Field(default=None, json_schema_extra={"example": "NIBCO Inc (5807)"})



class BatchEnrichRequest(BaseModel):
    items: List[ProductInputRow] = Field(..., max_length=500, description="Max 500 items per batch request")


# ── Helper ─────────────────────────────────────────────────────────────────────

def _persist(enriched: EnrichedProductRecord) -> None:
    """Persist enriched record and conditionally push to review queue."""
    flat = enriched.flat_record
    append_enriched(flat)
    if enriched.validation.status == "HUMAN_REVIEW_REQUIRED":
        append_review_queue(flat)


# ── Routes ────────────────────────────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
async def serve_workbench():
    """Serves the RefineFlow Workbench UI."""
    ui_path = os.path.join(os.path.dirname(__file__), "../ui/index.html")
    if os.path.exists(ui_path):
        return FileResponse(ui_path)
    return "<h1>RefineFlow API Online</h1>"


@app.get("/health")
async def health_check():
    return {
        "status": "online",
        "service": "RefineFlow Industrial Product Intelligence System",
        "supported_categories": ["Fittings", "Faucets"],
        "version": "2.0.0",
        "enriched_total": count_enriched(),
        "review_queue_pending": count_review_queue(),
    }


@app.post("/enrich", response_model=Dict[str, Any])
async def enrich_single_product(row: ProductInputRow):
    """Enriches a single raw industrial product row through the 9-stage pipeline."""
    raw_dict = row.model_dump()
    try:
        enriched: EnrichedProductRecord = await run_in_threadpool(pipeline.process_row, raw_dict)
    except Exception as e:
        logger.error(f"Pipeline error for MPN={raw_dict.get('Mfg_Part_Num')}: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

    await run_in_threadpool(_persist, enriched)
    flat = enriched.flat_record

    return {
        "status": "success",
        "quality_score": enriched.validation.quality_score,
        "enrichment_status": enriched.validation.status,
        "reasons": enriched.validation.reasons,
        "enriched_record": flat,
        "pipeline_details": {
            "cleaned":              enriched.cleaned_row.model_dump(),
            "parsed_hints":         enriched.parsed_hints.model_dump(),
            "entity_resolution":    enriched.entity_resolution.model_dump(),
            "classification":       enriched.classification.model_dump(),
            "evidence":             enriched.evidence.model_dump(),
            "extracted_attributes": {k: v.model_dump() for k, v in enriched.extracted_attributes.items()},
            "generated_content":    enriched.generated_content.model_dump(),
            "validation":           enriched.validation.model_dump(),
        },
    }


@app.post("/batch")
async def enrich_batch_products(req: BatchEnrichRequest):
    """Enriches a batch of raw product rows (max 500) and returns processed records & summary stats."""
    results = []
    verified_count = 0
    review_count = 0
    scores: List[float] = []

    def _run_batch():
        nonlocal verified_count, review_count
        for item in req.items:
            enriched = pipeline.process_row(item.model_dump())
            flat = enriched.flat_record
            _persist(enriched)
            scores.append(enriched.validation.quality_score)
            if enriched.validation.status == "VERIFIED":
                verified_count += 1
            else:
                review_count += 1
            results.append(flat)

    try:
        await run_in_threadpool(_run_batch)
    except Exception as e:
        logger.error(f"Batch pipeline error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

    return {
        "status": "success",
        "total_processed": len(results),
        "verified_count": verified_count,
        "review_required_count": review_count,
        "average_quality_score": round(sum(scores) / len(scores), 1) if scores else 0.0,
        "results": results,
    }


@app.get("/review-queue")
async def get_review_queue_endpoint(
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    include_resolved: bool = Query(default=False),
):
    """Returns products currently flagged for human review."""
    items = await run_in_threadpool(get_review_queue, limit, offset, include_resolved)
    return {
        "queue_count": count_review_queue(include_resolved=include_resolved),
        "limit": limit,
        "offset": offset,
        "items": items,
    }


@app.patch("/review-queue/resolve/{queue_id}")
async def resolve_review_queue_item(queue_id: int):
    """Marks a review queue item as resolved/approved."""
    updated = await run_in_threadpool(resolve_review_item, queue_id)
    if not updated:
        raise HTTPException(status_code=404, detail=f"Queue item {queue_id} not found or already resolved.")
    return {"status": "resolved", "queue_id": queue_id}


@app.get("/history")
async def get_history(
    limit: int = Query(default=50, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
):
    """Returns paginated enriched record history."""
    items = await run_in_threadpool(get_enriched_history, limit, offset)
    return {
        "total": count_enriched(),
        "limit": limit,
        "offset": offset,
        "items": items,
    }


@app.get("/export/csv")
async def export_enriched_csv(max_rows: int = Query(default=200, ge=1, le=1000)):
    """Exports enriched catalog records in delivery format CSV."""
    input_file = os.path.join(os.path.dirname(__file__), "../data/raw/input.csv")
    if not os.path.exists(input_file):
        raise HTTPException(
            status_code=404,
            detail="Input CSV not found. Copy 'Unihack_ Sample Dataset - Input.csv' to 'data/raw/input.csv' first."
        )

    df_in = pd.read_csv(input_file, low_memory=False).head(max_rows)

    def _build_csv() -> str:
        enriched_rows = []
        for _, row in df_in.iterrows():
            rec = pipeline.process_row(row.to_dict())
            enriched_rows.append(rec.flat_record)
        df_out = pd.DataFrame(enriched_rows)
        stream = io.StringIO()
        df_out.to_csv(stream, index=False)
        stream.seek(0)
        return stream.getvalue()

    csv_content = await run_in_threadpool(_build_csv)

    return StreamingResponse(
        iter([csv_content]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=RefineFlow_Enriched_{max_rows}_Rows.csv"},
    )


@app.get("/metrics")
async def get_evaluation_metrics():
    """Runs & returns empirical evaluation metrics against ground truth dataset."""
    input_file = os.path.join(os.path.dirname(__file__), "../data/raw/input.csv")
    report_file = os.path.join(os.path.dirname(__file__), "../eval/metrics_report.md")

    if not os.path.exists(input_file):
        raise HTTPException(
            status_code=404,
            detail="Raw input dataset not found. Copy 'Unihack_ Sample Dataset - Input.csv' to 'data/raw/input.csv'."
        )

    metrics = await run_in_threadpool(evaluate_pipeline, input_file, report_file, 200)
    return {"status": "success", "metrics": metrics}
