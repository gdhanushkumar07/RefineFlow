"""tests/test_faucets.py — pytest-compatible tests for Faucets category enrichment"""

import sys
import os
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from pipeline.run import ProductEnrichmentPipeline

RAW_FAUCET = {
    "Mfg_Part_Num": "5923-SRS",
    "Part_Desc":    "Moen Align One-Handle Pre-Rinse Spring Pulldown Kitchen Faucet 1.5 GPM Spot Resist Stainless",
    "Part_Manuf":   "Moen Incorporated (5923)",
    "DIB_Brand":    "Moen",
}


@pytest.fixture(scope="module")
def faucet_record():
    pipeline = ProductEnrichmentPipeline()
    return pipeline.process_row(RAW_FAUCET)


def test_faucet_manufacturer_resolved(faucet_record):
    flat = faucet_record.flat_record
    assert flat["MANUFACTURER_NAME"] in ("Moen Incorporated", "Moen", "Moen Inc")


def test_faucet_manufacturer_code_extracted(faucet_record):
    assert faucet_record.flat_record["MANUFACTURER_CODE"] == "5923"


def test_faucet_classpath_correct(faucet_record):
    assert faucet_record.flat_record["Classpath"] == "PLUMBING > FAUCETS & SINK ACCESSORIES > FAUCETS"


def test_faucet_quality_score_passing(faucet_record):
    assert faucet_record.flat_record["QUALITY_SCORE"] >= 70.0


def test_faucet_description_lengths(faucet_record):
    flat = faucet_record.flat_record
    assert len(flat.get("INVOICE_DESC", "")) <= 40
    assert len(flat.get("MOBILE_DESC",  "")) <= 80
    assert len(flat.get("SHORT_DESC",   "")) <= 120
