"""tests/test_content_generate.py — pytest-compatible tests for pipeline.content_generate"""

import sys
import os
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from pipeline.content_generate import generate_templated_content, smart_truncate


FULL_RECORD = {
    "BRAND_NAME":              "NIBCO",
    "MANUFACTURER_PART_NUMBER":"C5807",
    "Fitting Type":            "Elbow",
    "Connection Size":         "1/2 in",
    "Material":                "Copper",
    "Connection Type":         "C x C",
}


def test_char_limits_respected():
    content = generate_templated_content(FULL_RECORD)
    assert len(content.invoice_desc) <= 40,  f"invoice_desc too long: {len(content.invoice_desc)}"
    assert len(content.mobile_desc)  <= 80,  f"mobile_desc too long: {len(content.mobile_desc)}"
    assert len(content.short_desc)   <= 120, f"short_desc too long: {len(content.short_desc)}"


def test_brand_and_mpn_in_product_name():
    content = generate_templated_content(FULL_RECORD)
    assert "NIBCO" in content.product_name
    assert "C5807" in content.product_name


def test_item_features_generated():
    content = generate_templated_content(FULL_RECORD)
    assert isinstance(content.item_features, list)
    assert len(content.item_features) >= 1


def test_smart_truncate_no_word_break():
    """smart_truncate should not cut mid-word."""
    result = smart_truncate("Hello Beautiful World", max_length=12)
    assert result == "Hello"  # cuts at last whole word boundary
    assert len(result) <= 12


def test_smart_truncate_within_limit():
    """Short strings should pass through unchanged."""
    result = smart_truncate("Short", max_length=40)
    assert result == "Short"


def test_empty_optional_fields():
    """Missing optional attributes should not raise, just use fallbacks."""
    minimal = {"BRAND_NAME": "Acme", "MANUFACTURER_PART_NUMBER": "X99"}
    content = generate_templated_content(minimal)
    assert len(content.invoice_desc) <= 40
    assert "Acme" in content.product_name
