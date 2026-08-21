"""tests/test_api.py — pytest-compatible tests for api/main.py using FastAPI TestClient"""

import sys
import os
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

# Initialise SQLite store BEFORE importing the app (lifespan doesn't run under TestClient)
from api.store import init_db
init_db()

from fastapi.testclient import TestClient
from api.main import app

client = TestClient(app)

NIBCO_PAYLOAD = {
    "Mfg_Part_Num":  "C5807",
    "Part_Desc":     "NIBCO C5807 1/2 in Copper Wrot Solder Pressure 90-Degree Elbow Fitting",
    "E1_Brand":      "-- Unbranded --",
    "Unilog_Brand":  "-- No Unilog Brand --",
    "DIB_Brand":     "NIBCO",
    "Part_Manuf":    "NIBCO Inc (5807)",
}


def test_root_returns_ui():
    """GET / should return 200 and the workbench HTML."""
    res = client.get("/")
    assert res.status_code == 200


def test_health_check():
    """GET /health should return online status."""
    res = client.get("/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "online"
    assert "version" in body
    assert "enriched_total" in body
    assert "review_queue_pending" in body


def test_enrich_single_product():
    """POST /enrich should return a verified enriched record."""
    res = client.post("/enrich", json=NIBCO_PAYLOAD)
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "success"
    assert body["quality_score"] >= 70.0
    assert body["enrichment_status"] == "VERIFIED"
    assert body["enriched_record"]["MANUFACTURER_NAME"] in ("NIBCO Inc", "Nibco", "NIBCO")
    assert body["enriched_record"]["MANUFACTURER_CODE"] == "5807"


def test_enrich_pipeline_details_present():
    """POST /enrich response should include all pipeline_details keys."""
    res = client.post("/enrich", json=NIBCO_PAYLOAD)
    details = res.json()["pipeline_details"]
    for key in ("cleaned", "parsed_hints", "entity_resolution", "classification",
                "evidence", "extracted_attributes", "generated_content", "validation"):
        assert key in details, f"Missing pipeline_details key: {key}"


def test_batch_enrich():
    """POST /batch with 2 items should return 2 results."""
    payload = {"items": [NIBCO_PAYLOAD, NIBCO_PAYLOAD]}
    res = client.post("/batch", json=payload)
    assert res.status_code == 200
    body = res.json()
    assert body["total_processed"] == 2
    assert body["verified_count"] + body["review_required_count"] == 2


def test_batch_size_limit_enforced():
    """POST /batch with > 500 items should return 422 Unprocessable Entity."""
    oversized = {"items": [NIBCO_PAYLOAD] * 501}
    res = client.post("/batch", json=oversized)
    assert res.status_code == 422


def test_review_queue_endpoint():
    """GET /review-queue should return a valid response structure."""
    res = client.get("/review-queue")
    assert res.status_code == 200
    body = res.json()
    assert "queue_count" in body
    assert "items" in body
    assert isinstance(body["items"], list)


def test_history_endpoint():
    """GET /history should return paginated enriched history."""
    res = client.get("/history?limit=10&offset=0")
    assert res.status_code == 200
    body = res.json()
    assert "total" in body
    assert "items" in body
