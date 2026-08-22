import os
import sys
import io
import shutil
import pandas as pd
from typing import List, Dict, Any, Optional
from fastapi import FastAPI, HTTPException, Query, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, JSONResponse
from pydantic import BaseModel, Field

# Add project root to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from pipeline.run import ProductEnrichmentPipeline, EnrichedProductRecord
from pipeline.dataset_manager import dataset_manager, ColumnMapping, DatasetMetadata
from eval.score_against_ground_truth import evaluate_pipeline

app = FastAPI(
    title="RefineIQ — Industrial Product Intelligence API",
    description="Data-source agnostic industrial product intelligence, catalog enrichment, and master data validation engine.",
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


class CustomColumnMappingRequest(BaseModel):
    mpn: Optional[str] = None
    description: Optional[str] = None
    manufacturer: Optional[str] = None
    brand: Optional[str] = None


class BatchEnrichRequest(BaseModel):
    items: List[Dict[str, Any]]
    dataset_id: Optional[str] = "sample_200"
    custom_mapping: Optional[Dict[str, str]] = None


@app.get("/")
def api_index():
    return {
        "status": "online",
        "service": "RefineIQ Industrial Product Intelligence API",
        "version": "1.0.0",
        "frontend_url": "http://localhost:3000",
        "docs_url": "/docs",
        "endpoints": {
            "health": "/health",
            "datasets": "/datasets",
            "dataset_preview": "GET /datasets/{dataset_id}/preview",
            "dataset_upload": "POST /datasets/upload",
            "references": "/references",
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
        "architecture": "Data-Source Agnostic General Platform",
        "datasets_available": len(dataset_manager.datasets),
        "active_dataset": dataset_manager.active_dataset_id,
        "references_loaded": len(dataset_manager.reference_registry),
        "supported_categories": ["Fittings", "Valves", "Faucets", "Abrasives", "Building Materials", "Electrical"],
        "version": "1.0.0",
    }


# ==========================================
# DATA SOURCE / DATASET MANAGEMENT ENDPOINTS
# ==========================================

@app.get("/datasets")
def list_datasets():
    """Lists all registered product input datasets."""
    return {
        "active_dataset_id": dataset_manager.active_dataset_id,
        "datasets": dataset_manager.list_datasets(),
    }


@app.get("/datasets/{dataset_id}")
def get_dataset(dataset_id: str):
    """Retrieves metadata for a specific dataset."""
    meta = dataset_manager.get_dataset(dataset_id)
    if not meta:
        raise HTTPException(status_code=404, detail=f"Dataset '{dataset_id}' not found.")
    return meta.model_dump()


@app.get("/datasets/{dataset_id}/preview")
def get_dataset_preview(dataset_id: str, limit: int = Query(default=5, ge=1, le=50)):
    """Retrieves preview rows, column list, and inferred mapping for a dataset."""
    try:
        return dataset_manager.get_dataset_preview(dataset_id, limit=limit)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.post("/datasets/{dataset_id}/mapping")
def update_dataset_mapping(dataset_id: str, mapping: CustomColumnMappingRequest):
    """Overrides or confirms the schema column mapping for a dataset."""
    try:
        meta = dataset_manager.update_mapping(dataset_id, mapping.model_dump(exclude_unset=True))
        return {
            "status": "success",
            "dataset": meta.model_dump()
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.post("/datasets/upload")
async def upload_dataset(
    file: UploadFile = File(...),
    custom_name: Optional[str] = Form(default=None),
    sheet_name: Optional[str] = Form(default=None),
):
    """
    Uploads a new CSV or multi-sheet XLSX product catalog file,
    inspects sheets and schema, and registers it as a usable dataset.
    """
    fname = file.filename
    ext = os.path.splitext(fname)[1].lower()
    if ext not in [".csv", ".xlsx", ".xls"]:
        raise HTTPException(status_code=400, detail="Only .csv, .xlsx, and .xls files are supported.")

    save_path = os.path.join(dataset_manager.data_uploads_dir, fname)
    with open(save_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        meta = dataset_manager.inspect_and_register_file(
            filepath=save_path,
            custom_name=custom_name,
            is_demo=False,
            sheet_name=sheet_name
        )
        return {
            "status": "success",
            "message": f"Dataset '{meta.name}' uploaded and registered successfully.",
            "dataset": meta.model_dump(),
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to process uploaded file: {str(e)}")


@app.get("/references")
def list_reference_sources():
    """Lists all reference data registries, records count, and load status."""
    return {
        "status": "success",
        "references": dataset_manager.list_references(),
    }


@app.get("/presets")
def get_presets():
    return PRESET_PRODUCTS


# ==========================================
# PRODUCT ENRICHMENT & BATCH ENDPOINTS
# ==========================================

@app.post("/enrich", response_model=Dict[str, Any])
def enrich_single_product(row: Dict[str, Any]):
    """
    Enriches a single raw industrial product row through the complete 11-stage pipeline.
    Works with universal schema headers or custom column mappings.
    """
    try:
        enriched: EnrichedProductRecord = pipeline.process_row(row)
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
    Enriches an arbitrary batch of raw product rows with individual error isolation.
    """
    batch_res = pipeline.process_batch(req.items, custom_mapping=req.custom_mapping)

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
        "dataset_id": req.dataset_id,
        **batch_res
    }


@app.get("/batch/dataset")
def run_dataset_batch(
    dataset_id: str = Query(default="sample_200"),
    max_rows: Optional[int] = Query(default=None, ge=1, le=5000),
    offset: int = Query(default=0, ge=0),
):
    """
    Enriches rows dynamically from ANY selected dataset and returns summary & row list.
    """
    try:
        raw_rows = dataset_manager.get_dataset_rows(dataset_id=dataset_id, limit=max_rows, offset=offset)
        meta = dataset_manager.get_dataset(dataset_id)
        custom_mapping = meta.recognized_mapping.model_dump() if meta else None

        batch_out = pipeline.process_batch(raw_rows, custom_mapping=custom_mapping)
        return {
            "status": "success",
            "dataset_id": dataset_id,
            "dataset_name": meta.name if meta else dataset_id,
            "total_available_rows": meta.total_rows if meta else len(raw_rows),
            "has_ground_truth": meta.has_ground_truth if meta else False,
            "detected_category": meta.detected_category if meta else "General Industrial",
            **batch_out
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/review-queue")
def get_review_queue(limit: int = Query(default=50, ge=1, le=500)):
    """
    Returns products currently flagged for human review with candidate alternatives.
    """
    return {
        "queue_count": len(REVIEW_QUEUE_STORE),
        "items": REVIEW_QUEUE_STORE[:limit]
    }


@app.get("/export/csv")
def export_enriched_csv(
    dataset_id: str = Query(default="sample_200"),
    max_rows: Optional[int] = Query(default=None, ge=1, le=5000)
):
    """
    Exports enriched catalog records in delivery format CSV with full audit columns for the selected dataset.
    """
    try:
        raw_rows = dataset_manager.get_dataset_rows(dataset_id=dataset_id, limit=max_rows)
        meta = dataset_manager.get_dataset(dataset_id)
        custom_mapping = meta.recognized_mapping.model_dump() if meta else None

        batch_out = pipeline.process_batch(raw_rows, custom_mapping=custom_mapping)
        df_out = pd.DataFrame(batch_out["records"])

        stream = io.StringIO()
        df_out.to_csv(stream, index=False)
        stream.seek(0)

        clean_name = (meta.name if meta else dataset_id).replace(" ", "_")
        filename = f"{clean_name}_RefineIQ_Enriched_{len(raw_rows)}_Rows.csv"

        return StreamingResponse(
            iter([stream.getvalue()]),
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.get("/metrics")
def get_evaluation_metrics(
    dataset_id: str = Query(default="sample_200"),
    max_rows: Optional[int] = Query(default=None, ge=1, le=5000)
):
    """
    Runs & returns dynamic evaluation metrics for any selected dataset.
    """
    meta = dataset_manager.get_dataset(dataset_id)
    if not meta or not os.path.exists(meta.filepath):
        raise HTTPException(status_code=404, detail=f"Dataset '{dataset_id}' not found.")

    raw_rows = dataset_manager.get_dataset_rows(dataset_id=dataset_id, limit=max_rows)
    custom_mapping = meta.recognized_mapping.model_dump() if meta else None

    report_file = os.path.join(os.path.dirname(__file__), f"../eval/{dataset_id}_metrics_report.md")

    metrics = evaluate_pipeline(
        raw_rows,
        output_report_path=report_file,
        max_rows=max_rows,
        custom_mapping=custom_mapping
    )

    return {
        "status": "success",
        "dataset_id": dataset_id,
        "dataset_name": meta.name,
        "has_ground_truth": meta.has_ground_truth,
        "detected_category": meta.detected_category,
        "metrics": metrics
    }
