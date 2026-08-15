import os
import sys
import io
import pandas as pd
from typing import List, Dict, Any, Optional
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, FileResponse, StreamingResponse
from pydantic import BaseModel, Field

# Add project root to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from pipeline.run import ProductEnrichmentPipeline, EnrichedProductRecord
from eval.score_against_ground_truth import evaluate_pipeline

app = FastAPI(
    title="RefineFlow — Industrial Product Intelligence API",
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


class ProductInputRow(BaseModel):
    Mfg_Part_Num: Optional[str] = Field(default=None, example="C5807")
    Part_Desc: Optional[str] = Field(default=None, example="NIBCO C5807 1/2 in Copper Wrot Solder Pressure 90-Degree Elbow Fitting")
    E1_Brand: Optional[str] = Field(default=None, example="-- Unbranded --")
    Unilog_Brand: Optional[str] = Field(default=None, example="-- No Unilog Brand --")
    DIB_Brand: Optional[str] = Field(default=None, example="NIBCO")
    Part_Manuf: Optional[str] = Field(default=None, example="NIBCO Inc (5807)")


class BatchEnrichRequest(BaseModel):
    items: List[ProductInputRow]


@app.get("/", response_class=HTMLResponse)
def serve_workbench():
    """
    Serves the RefineFlow Workbench UI.
    """
    ui_path = os.path.join(os.path.dirname(__file__), "../ui/index.html")
    if os.path.exists(ui_path):
        return FileResponse(ui_path)
    return "<h1>RefineFlow API Online</h1>"


@app.get("/health")
def health_check():
    return {
        "status": "online",
        "service": "RefineFlow Industrial Product Intelligence System",
        "supported_categories": ["Fittings", "Faucets"],
        "version": "1.0.0",
    }


@app.post("/enrich", response_model=Dict[str, Any])
def enrich_single_product(row: ProductInputRow):
    """
    Enriches a single raw industrial product row through the 9-stage pipeline.
    """
    try:
        raw_dict = row.model_dump()
        enriched: EnrichedProductRecord = pipeline.process_row(raw_dict)
        flat = enriched.flat_record

        ENRICHED_HISTORY_STORE.append(flat)

        if enriched.validation.status == "HUMAN_REVIEW_REQUIRED":
            REVIEW_QUEUE_STORE.append(flat)

        return {
            "status": "success",
            "quality_score": enriched.validation.quality_score,
            "enrichment_status": enriched.validation.status,
            "reasons": enriched.validation.reasons,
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
    Enriches a batch of raw product rows and returns processed records & summary statistics.
    """
    results = []
    verified_count = 0
    review_count = 0
    scores = []

    for item in req.items:
        enriched = pipeline.process_row(item.model_dump())
        flat = enriched.flat_record

        ENRICHED_HISTORY_STORE.append(flat)
        scores.append(enriched.validation.quality_score)

        if enriched.validation.status == "VERIFIED":
            verified_count += 1
        else:
            review_count += 1
            REVIEW_QUEUE_STORE.append(flat)

        results.append(flat)

    return {
        "status": "success",
        "total_processed": len(results),
        "verified_count": verified_count,
        "review_required_count": review_count,
        "average_quality_score": round(sum(scores) / len(scores), 1) if scores else 0.0,
        "results": results,
    }


@app.get("/review-queue")
def get_review_queue(limit: int = Query(default=50, ge=1, le=200)):
    """
    Returns products currently flagged for human review.
    """
    return {
        "queue_count": len(REVIEW_QUEUE_STORE),
        "items": REVIEW_QUEUE_STORE[:limit]
    }


@app.get("/export/csv")
def export_enriched_csv(max_rows: int = Query(default=200, ge=1, le=1000)):
    """
    Exports enriched catalog records in delivery format CSV.
    """
    input_file = os.path.join(os.path.dirname(__file__), "../data/raw/input.csv")
    if not os.path.exists(input_file):
        raise HTTPException(status_code=404, detail="Input CSV not found.")

    df_in = pd.read_csv(input_file, low_memory=False).head(max_rows)
    enriched_rows = []

    for _, row in df_in.iterrows():
        rec = pipeline.process_row(row.to_dict())
        enriched_rows.append(rec.flat_record)

    df_out = pd.DataFrame(enriched_rows)
    stream = io.StringIO()
    df_out.to_csv(stream, index=False)
    stream.seek(0)

    return StreamingResponse(
        iter([stream.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=RefineFlow_Enriched_Delivery_Format_{max_rows}_Rows.csv"}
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
