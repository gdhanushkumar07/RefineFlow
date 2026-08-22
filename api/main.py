import os
import sys
import io
import pandas as pd
from typing import List, Dict, Any, Optional
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, JSONResponse
from pydantic import BaseModel, Field

# Add project root to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from pipeline.run import ProductEnrichmentPipeline, EnrichedProductRecord
from eval.score_against_ground_truth import evaluate_pipeline

app = FastAPI(
    title="RefineIQ — Industrial Product Intelligence API",
    description="Controlled product-enrichment engine for industrial e-commerce catalog data.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

pipeline = ProductEnrichmentPipeline()
REVIEW_QUEUE_STORE: List[Dict[str, Any]] = []
ENRICHED_HISTORY_STORE: List[Dict[str, Any]] = []

PRESET_PRODUCTS = [
    {
        "id": "preset_best_case",
        "tag": "BEST CASE",
        "name": "NIBCO Copper 90° Elbow (100% LOV Match)",
        "row": {
            "Mfg_Part_Num": "C5807",
            "Part_Desc": "NIBCO C5807 1/2 in Copper Wrot Solder Pressure 90-Degree Elbow Fitting",
            "E1_Brand": "-- Unbranded --",
            "Unilog_Brand": "-- No Unilog Brand --",
            "DIB_Brand": "NIBCO",
            "Part_Manuf": "NIBCO Inc (5807)"
        }
    },
    {
        "id": "preset_norm_case",
        "tag": "NORMALIZATION CASE",
        "name": "Apollo Brass Valve (FPT -> FNPT & PSI Normalization)",
        "row": {
            "Mfg_Part_Num": "70-104-01",
            "Part_Desc": "Apollo Valves 70-104-01 3/4 in Lead-Free Brass Ball Valve FPT x FPT 600 PSI",
            "E1_Brand": "-- Unbranded --",
            "Unilog_Brand": "-- No Unilog Brand --",
            "DIB_Brand": "Apollo",
            "Part_Manuf": "Apollo Valves (APOLL)"
        }
    },
    {
        "id": "preset_review_case",
        "tag": "HARD / REVIEW CASE",
        "name": "Cryptic Part (Missing Manufacturer '-' -> Review Queue)",
        "row": {
            "Mfg_Part_Num": "99214-X",
            "Part_Desc": "1/2\" Hex Bushing Black Iron 150#",
            "E1_Brand": "-- Unbranded --",
            "Unilog_Brand": "-- No Unilog Brand --",
            "DIB_Brand": "",
            "Part_Manuf": "-"
        }
    }
]


class ProductInputRow(BaseModel):
    Mfg_Part_Num: Optional[str] = Field(default=None, example="C5807")
    Part_Desc: Optional[str] = Field(default=None, example="NIBCO C5807 1/2 in Copper Wrot Solder Pressure 90-Degree Elbow Fitting")
    E1_Brand: Optional[str] = Field(default=None, example="-- Unbranded --")
    Unilog_Brand: Optional[str] = Field(default=None, example="-- No Unilog Brand --")
    DIB_Brand: Optional[str] = Field(default=None, example="NIBCO")
    Part_Manuf: Optional[str] = Field(default=None, example="NIBCO Inc (5807)")


class BatchEnrichRequest(BaseModel):
    items: List[ProductInputRow]


@app.get("/")
def api_index():
    """
    RefineIQ API Index. The official frontend is served at http://localhost:3000.
    """
    return {
        "status": "online",
        "service": "RefineIQ Industrial Product Intelligence API",
        "version": "1.0.0",
        "frontend_url": "http://localhost:3000",
        "docs_url": "/docs",
        "endpoints": {
            "health": "/health",
            "presets": "/presets",
            "enrich": "POST /enrich",
            "batch": "POST /batch",
            "batch_dataset": "GET /batch/dataset",
            "review_queue": "GET /review-queue",
            "metrics": "GET /metrics",
            "export_csv": "GET /export/csv",
        },
    }


@app.get("/health")
def health_check():
    return {
        "status": "online",
        "service": "RefineIQ Industrial Product Intelligence System",
        "supported_categories": ["Fittings", "Valves", "Faucets", "Abrasives", "Building Materials", "Electrical"],
        "primary_demo_category": "Fittings",
        "version": "1.0.0",
        "engines": {
            "ai_engine": "Active (Deterministic First + Constrained Fallback)",
            "reference_data": "Active (6 Master Controlled Tables)",
            "evidence_engine": "Active (Domain-Locked Spec Citations)"
        }
    }


@app.get("/presets")
def get_presets():
    return PRESET_PRODUCTS


@app.post("/enrich", response_model=Dict[str, Any])
def enrich_single_product(row: ProductInputRow):
    """
    Enriches a single raw industrial product row through the complete 11-stage pipeline.
    """
    try:
        raw_dict = row.model_dump()
        enriched: EnrichedProductRecord = pipeline.process_row(raw_dict)
        flat = enriched.flat_record

        ENRICHED_HISTORY_STORE.append(flat)

        if enriched.validation.status == "HUMAN_REVIEW_REQUIRED":
            REVIEW_QUEUE_STORE.append({
                "record": flat,
                "reasons": enriched.validation.reasons,
                "structured_errors": [e.model_dump() for e in enriched.validation.structured_errors],
                "candidates": {
                    "manufacturer_candidates": ["NIBCO Inc", "Apollo Valves", "Charlotte Pipe", "Mueller Industries"],
                    "brand_candidates": ["NIBCO", "Apollo", "Charlotte Pipe", "Mueller"]
                }
            })

        return {
            "status": "success",
            "quality_score": enriched.validation.quality_score,
            "enrichment_status": enriched.validation.status,
            "reasons": enriched.validation.reasons,
            "structured_errors": [e.model_dump() for e in enriched.validation.structured_errors],
            "quality_breakdown": enriched.validation.breakdown.model_dump(),
            "stage_traces": [s.model_dump() for s in enriched.stage_traces],
            "enriched_record": flat,
            "pipeline_details": {
                "cleaned": enriched.cleaned_row.model_dump(),
                "parsed_hints": enriched.parsed_hints.model_dump(),
                "entity_resolution": enriched.entity_resolution.model_dump(),
                "classification": enriched.classification.model_dump(),
                "evidence": enriched.evidence.model_dump(),
                "extracted_attributes": {k: v.model_dump() for k, v in enriched.extracted_attributes.items()},
                "generated_content": enriched.generated_content.model_dump(),
                "validation": enriched.validation.model_dump(),
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/batch")
def enrich_batch_products(req: BatchEnrichRequest):
    """
    Enriches a batch of raw product rows with individual error isolation.
    """
    raw_dicts = [item.model_dump() for item in req.items]
    batch_res = pipeline.process_batch(raw_dicts)

    for rec in batch_res["records"]:
        ENRICHED_HISTORY_STORE.append(rec)
        if rec.get("ENRICHMENT_STATUS") == "HUMAN_REVIEW_REQUIRED":
            REVIEW_QUEUE_STORE.append({
                "record": rec,
                "reasons": [rec.get("REVIEW_REASONS", "")],
                "structured_errors": [],
                "candidates": {
                    "manufacturer_candidates": ["NIBCO Inc", "Apollo Valves", "Charlotte Pipe", "Mueller Industries"],
                    "brand_candidates": ["NIBCO", "Apollo", "Charlotte Pipe", "Mueller"]
                }
            })

    return {
        "status": "success",
        **batch_res
    }


@app.get("/batch/dataset")
def run_dataset_batch(max_rows: int = Query(default=200, ge=1, le=1000)):
    """
    Enriches rows directly from data/raw/input.csv and returns batch summary & row list.
    """
    input_file = os.path.join(os.path.dirname(__file__), "../data/raw/input.csv")
    if not os.path.exists(input_file):
        raise HTTPException(status_code=404, detail="Input CSV not found.")

    df_in = pd.read_csv(input_file, low_memory=False).head(max_rows)
    raw_rows = [row.to_dict() for _, row in df_in.iterrows()]

    batch_out = pipeline.process_batch(raw_rows)
    return {
        "status": "success",
        **batch_out
    }


@app.get("/review-queue")
def get_review_queue(limit: int = Query(default=50, ge=1, le=200)):
    """
    Returns products currently flagged for human review with candidate alternatives.
    """
    return {
        "queue_count": len(REVIEW_QUEUE_STORE),
        "items": REVIEW_QUEUE_STORE[:limit]
    }


@app.get("/export/csv")
def export_enriched_csv(max_rows: int = Query(default=200, ge=1, le=1000)):
    """
    Exports enriched catalog records in delivery format CSV with full audit columns.
    """
    input_file = os.path.join(os.path.dirname(__file__), "../data/raw/input.csv")
    if not os.path.exists(input_file):
        raise HTTPException(status_code=404, detail="Input CSV not found.")

    df_in = pd.read_csv(input_file, low_memory=False).head(max_rows)
    raw_rows = [row.to_dict() for _, row in df_in.iterrows()]

    batch_out = pipeline.process_batch(raw_rows)
    df_out = pd.DataFrame(batch_out["records"])

    stream = io.StringIO()
    df_out.to_csv(stream, index=False)
    stream.seek(0)

    return StreamingResponse(
        iter([stream.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=RefineIQ_Enriched_Delivery_Format_{max_rows}_Rows.csv"}
    )


@app.get("/metrics")
def get_evaluation_metrics():
    """
    Runs & returns empirical evaluation metrics against ground truth dataset.
    """
    input_file = os.path.join(os.path.dirname(__file__), "../data/raw/input.csv")
    report_file = os.path.join(os.path.dirname(__file__), "../eval/metrics_report.md")

    if not os.path.exists(input_file):
        raise HTTPException(status_code=404, detail="Raw input dataset not found.")

    metrics = evaluate_pipeline(input_file, report_file, max_rows=200)
    return {
        "status": "success",
        "metrics": metrics
    }
