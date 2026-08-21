"""tests/test_validate.py — pytest-compatible tests for pipeline.validate"""

import sys
import os
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from pipeline.validate import validate_enriched_product

GOOD_RECORD = {
    "MANUFACTURER_NAME":       "NIBCO",
    "BRAND_NAME":              "NIBCO",
    "MANUFACTURER_PART_NUMBER":"C5807",
    "Classpath":               "PLUMBING > FITTINGS > PIPE FITTINGS",
    "Fitting Type":            "Elbow",
    "Connection Type":         "C x C",
    "Connection Size":         "1/2 in",
    "Material":                "Copper",
    "INVOICE_DESC":            "NIBCO C5807 1/2 in Copper Elbow",
    "MOBILE_DESC":             "NIBCO C5807 1/2 in Copper 90-Deg Pressure Elbow",
    "SHORT_DESC":              "NIBCO C5807 1/2 in Copper Wrot Solder Pressure 90-Degree Elbow Fitting",
    "evidence_status":         "verified",
}

GOOD_ATTRS = {
    "Fitting Type":   {"value": "Elbow",  "is_valid_lov": True, "source": "evidence"},
    "Connection Size":{"value": "1/2 in", "is_valid_lov": True, "source": "evidence"},
    "Material":       {"value": "Copper", "is_valid_lov": True, "source": "evidence"},
}


def test_valid_record_is_verified():
    report = validate_enriched_product(GOOD_RECORD, GOOD_ATTRS)
    assert report.status == "VERIFIED"
    assert report.quality_score >= 85.0
    assert report.field_completeness_rate == 1.0
    assert report.lov_validity_rate == 1.0
    assert report.format_compliance_rate == 1.0


def test_incomplete_record_requires_review():
    bad_record = {
        "MANUFACTURER_NAME": "NIBCO",
        # Missing BRAND_NAME, MANUFACTURER_PART_NUMBER, Classpath, Fitting Type
        "INVOICE_DESC": "X" * 60,  # intentionally exceeds 40-char limit
    }
    report = validate_enriched_product(bad_record)
    assert report.status == "HUMAN_REVIEW_REQUIRED"
    assert len(report.reasons) > 0


def test_invoice_desc_exceeds_limit():
    """INVOICE_DESC exceeding 40 chars should be flagged."""
    record = {**GOOD_RECORD, "INVOICE_DESC": "A" * 41}
    report = validate_enriched_product(record, GOOD_ATTRS)
    assert any("INVOICE_DESC" in r for r in report.reasons)


def test_low_mfr_match_score_triggers_review():
    record = {**GOOD_RECORD, "mfr_match_score": 50.0}
    report = validate_enriched_product(record, GOOD_ATTRS)
    assert any("Manufacturer resolution score" in r for r in report.reasons)


def test_invalid_lov_attribute_flagged():
    bad_attrs = {
        "Fitting Type": {"value": "BogusType", "is_valid_lov": False, "source": "description"},
    }
    report = validate_enriched_product(GOOD_RECORD, bad_attrs)
    assert any("invalid non-LOV" in r for r in report.reasons)
