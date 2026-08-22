import sys
import os
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from api.main import app

client = TestClient(app)


def test_api_endpoints():
    # 1. Root API Index route
    res_root = client.get("/")
    assert res_root.status_code == 200
    assert "RefineIQ" in res_root.json()["service"]
    assert res_root.json()["frontend_url"] == "http://localhost:3000"
    print("Root API index endpoint test passed!")

    # 2. Health check
    res_health = client.get("/health")
    assert res_health.status_code == 200
    assert res_health.json()["status"] == "online"
    print("Health check endpoint test passed!")

    # 3. Enrich single item
    payload = {
        "Mfg_Part_Num": "C5807",
        "Part_Desc": "NIBCO C5807 1/2 in Copper Wrot Solder Pressure 90-Degree Elbow Fitting",
        "E1_Brand": "-- Unbranded --",
        "Unilog_Brand": "-- No Unilog Brand --",
        "DIB_Brand": "NIBCO",
        "Part_Manuf": "NIBCO Inc (5807)",
    }

    res_enrich = client.post("/enrich", json=payload)
    assert res_enrich.status_code == 200
    body = res_enrich.json()
    assert body["status"] == "success"
    assert body["quality_score"] >= 70.0
    assert body["enrichment_status"] == "VERIFIED"
    assert body["enriched_record"]["MANUFACTURER_NAME"] in ["NIBCO Inc", "Nibco", "NIBCO"]
    assert body["enriched_record"]["MANUFACTURER_CODE"] == "5807"
    print("Enrich endpoint test passed!")

    # 4. Metrics endpoint
    res_metrics = client.get("/metrics")
    assert res_metrics.status_code == 200
    assert res_metrics.json()["metrics"]["total_rows_evaluated"] == 200
    print("Metrics endpoint test passed!")

    # 5. Export CSV endpoint
    res_csv = client.get("/export/csv?max_rows=5")
    assert res_csv.status_code == 200
    assert "text/csv" in res_csv.headers["content-type"]
    assert "MANUFACTURER_NAME" in res_csv.text
    print("CSV Export endpoint test passed!")

    print("✅ All API, UI, and CSV Export tests passed successfully!")


if __name__ == "__main__":
    test_api_endpoints()
