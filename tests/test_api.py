import sys
import os
import io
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
    assert res_health.json()["datasets_available"] >= 3
    print("Health check endpoint test passed!")

    # 3. Datasets listing & inspection
    res_ds = client.get("/datasets")
    assert res_ds.status_code == 200
    datasets = res_ds.json()["datasets"]
    assert len(datasets) >= 3
    ds_ids = [d["id"] for d in datasets]
    assert "sample_200" in ds_ids
    assert "sample_1000" in ds_ids
    print("Datasets listing test passed!")

    # 4. Dataset preview
    res_prev = client.get("/datasets/sample_200/preview?limit=3")
    assert res_prev.status_code == 200
    prev_body = res_prev.json()
    assert len(prev_body["preview_rows"]) == 3
    assert "columns" in prev_body
    assert "mapping" in prev_body
    print("Dataset preview test passed!")

    # 5. References listing
    res_ref = client.get("/references")
    assert res_ref.status_code == 200
    refs = res_ref.json()["references"]
    assert len(refs) >= 6
    print("Reference registries test passed!")

    # 6. Single item enrichment with universal mapping
    payload = {
        "Part Number": "C5807",
        "Product Description": "NIBCO C5807 1/2 in Copper Wrot Solder Pressure 90-Degree Elbow Fitting",
        "Manufacturer": "NIBCO Inc (5807)",
        "Brand": "NIBCO"
    }
    res_enrich = client.post("/enrich", json=payload)
    assert res_enrich.status_code == 200
    body = res_enrich.json()
    assert body["status"] == "success"
    assert body["quality_score"] >= 70.0
    assert body["enrichment_status"] == "VERIFIED"
    assert body["enriched_record"]["MANUFACTURER_NAME"] in ["NIBCO Inc", "Nibco", "NIBCO"]
    print("Universal schema single-item enrichment test passed!")

    # 7. Batch enrichment with dataset selector
    res_batch = client.get("/batch/dataset?dataset_id=sample_25")
    assert res_batch.status_code == 200
    batch_body = res_batch.json()
    assert batch_body["total_processed"] == 25
    assert batch_body["verified_count"] >= 20
    print("Dynamic batch enrichment test passed!")

    # 8. Metrics endpoint for dataset
    res_metrics = client.get("/metrics?dataset_id=sample_25")
    assert res_metrics.status_code == 200
    assert res_metrics.json()["metrics"]["total_rows_evaluated"] == 25
    print("Dynamic dataset metrics test passed!")

    # 9. Export CSV endpoint with custom dataset
    res_csv = client.get("/export/csv?dataset_id=sample_25&max_rows=5")
    assert res_csv.status_code == 200
    assert "text/csv" in res_csv.headers["content-type"]
    assert "MANUFACTURER_NAME" in res_csv.text
    print("Dynamic CSV Export endpoint test passed!")

    # 10. File Upload simulation (CSV)
    test_csv_content = "Part Number,Product Description,Manufacturer,Brand\nTEST-101,1/2 in Brass Ball Valve,Apollo Valves,Apollo\n"
    res_upload = client.post(
        "/datasets/upload",
        files={"file": ("test_catalog.csv", io.BytesIO(test_csv_content.encode("utf-8")), "text/csv")},
        data={"custom_name": "Test Industrial Catalog"}
    )
    assert res_upload.status_code == 200
    uploaded_meta = res_upload.json()["dataset"]
    assert uploaded_meta["total_rows"] == 1
    assert uploaded_meta["recognized_mapping"]["mpn"] == "Part Number"
    print("Dynamic dataset upload and schema inference test passed!")

    print("✅ All Data-Source Agnostic API, UI, and CSV Export tests passed successfully!")


if __name__ == "__main__":
    test_api_endpoints()
