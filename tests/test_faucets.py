import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from pipeline.run import ProductEnrichmentPipeline


def test_faucets_category():
    pipeline = ProductEnrichmentPipeline()

    raw_faucet = {
        "Mfg_Part_Num": "5923-SRS",
        "Part_Desc": "Moen Align One-Handle Pre-Rinse Spring Pulldown Kitchen Faucet 1.5 GPM Spot Resist Stainless",
        "Part_Manuf": "Moen Incorporated (5923)",
        "DIB_Brand": "Moen",
    }

    record = pipeline.process_row(raw_faucet)
    flat = record.flat_record

    print("Enriched Faucet Record:", flat)

    assert flat["MANUFACTURER_NAME"] in ["Moen Incorporated", "Moen"]
    assert flat["MANUFACTURER_CODE"] == "5923"
    assert flat["Classpath"] == "PLUMBING > FAUCETS & SINK ACCESSORIES > FAUCETS"
    assert flat["QUALITY_SCORE"] >= 70.0

    print("✅ Faucets stretch category test passed successfully!")


if __name__ == "__main__":
    test_faucets_category()
