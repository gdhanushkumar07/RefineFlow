"""tests/test_phase6_phase7.py — pytest-compatible tests for Stage 8 (Content Generator) + Stage 5 (RAG Evidence)"""

import sys
import os
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from pipeline.content_generate import generate_templated_content, smart_truncate
from pipeline.evidence_retrieval import retrieve_manufacturer_evidence, is_valid_manufacturer_domain

RECORD = {
    "BRAND_NAME":               "NIBCO",
    "MANUFACTURER_NAME":        "NIBCO Inc",
    "MANUFACTURER_PART_NUMBER": "C5807",
    "Fitting Type":             "Elbow",
    "Connection Size":          "1/2 in",
    "Material":                 "Copper",
    "Connection Type":          "C x C",
}


# ── Phase 6 — Content Generator ───────────────────────────────────────────────

def test_content_char_limits():
    content = generate_templated_content(RECORD)
    assert len(content.invoice_desc) <= 40
    assert len(content.mobile_desc)  <= 80
    assert len(content.short_desc)   <= 120


def test_content_item_features():
    content = generate_templated_content(RECORD)
    assert len(content.item_features) > 0


def test_content_brand_in_title():
    content = generate_templated_content(RECORD)
    assert "NIBCO" in content.product_name


# ── Phase 7 — RAG Evidence Domain Locking ────────────────────────────────────

@pytest.mark.parametrize("bad_url", [
    "https://www.amazon.com/dp/B000123",
    "https://www.grainger.com/product/123",
    "https://www.zoro.com/item/xyz",
    "https://www.walmart.com/ip/123",
])
def test_marketplace_urls_rejected(bad_url):
    assert not is_valid_manufacturer_domain(bad_url), f"Should reject marketplace URL: {bad_url}"


def test_authoritative_manufacturer_url_accepted():
    assert is_valid_manufacturer_domain("https://www.nibco.com/valves", mfr_name="NIBCO Inc")


def test_evidence_retrieval_verified_status():
    evidence = retrieve_manufacturer_evidence(
        "NIBCO Inc", "C5807",
        spec_sheet_url="https://www.nibco.com/specs/C5807.pdf"
    )
    assert evidence.evidence_status == "verified"
    assert "nibco.com" in (evidence.source_url or "")


def test_evidence_chunks_returned():
    evidence = retrieve_manufacturer_evidence("NIBCO Inc", "C5807")
    assert len(evidence.chunks) >= 2


def test_evidence_none_when_no_mfr():
    evidence = retrieve_manufacturer_evidence(None, None)
    assert evidence.evidence_status == "none"
