"""tests/test_clean.py — pytest-compatible tests for pipeline.clean"""

import sys
import os
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from pipeline.clean import clean_input_row, clean_text_field


def test_clean_input_row_basic():
    """Stage 1: whitespace stripping, tab normalisation, placeholder removal."""
    sample_raw = {
        "Mfg_Part_Num": "  435952-B21  ",
        "Part_Desc": "Intel Xeon E5335 DL360 G5(2.0GHz/4-core)\tFull Kit ",
        "E1_Brand": "-- Unbranded --",
        "Unilog_Brand": "-- No Unilog Brand --",
        "DIB_Brand": "HEWLETT-PACKARD",
        "Part_Manuf": "HP INC",
    }

    cleaned = clean_input_row(sample_raw)

    assert cleaned.mfg_part_num == "435952-B21"
    assert cleaned.part_desc == "Intel Xeon E5335 DL360 G5(2.0GHz/4-core) Full Kit"
    assert cleaned.e1_brand is None,       "E1_Brand placeholder should become None"
    assert cleaned.unilog_brand is None,   "Unilog_Brand placeholder should become None"
    assert cleaned.dib_brand == "HEWLETT-PACKARD"
    assert cleaned.part_manuf == "HP INC"
    assert cleaned.brand_candidate_raw == "HEWLETT-PACKARD"


def test_clean_text_field_nulls():
    """clean_text_field should return None for None, empty, NaN-like values."""
    assert clean_text_field(None) is None
    assert clean_text_field("") is None
    assert clean_text_field("   ") is None
    assert clean_text_field("null") is None
    assert clean_text_field("None") is None
    assert clean_text_field("undefined") is None
    assert clean_text_field("n/a") is None


def test_clean_text_field_whitespace_normalization():
    """clean_text_field should collapse tabs and multiple spaces."""
    result = clean_text_field("Hello\t\t World   !")
    assert result == "Hello World !"


def test_clean_text_field_placeholder_variants():
    """All placeholder dash-patterns should be stripped."""
    assert clean_text_field("-- No DIB Brand --") is None
    assert clean_text_field("-- N/A --") is None
    assert clean_text_field("-- none --") is None
    assert clean_text_field("-- --") is None
