"""tests/test_normalize.py — pytest-compatible tests for pipeline.normalize"""

import sys
import os
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from pipeline.normalize import (
    normalize_uom,
    decimal_to_approved_fraction,
    normalize_numeric_dimension,
    format_value_with_uom,
)


# ── UOM normalisation ─────────────────────────────────────────────────────────

@pytest.mark.parametrize("raw, expected", [
    ("INCH", "in"),
    ('"', "in"),
    ("inches", "in"),
    ("PSI", "psi"),
    ("lbs.", "lb"),
    ("pounds", "lb"),
    ("feet", "ft"),
    ("'", "ft"),
    ("gpm", "gpm"),
    ("GPM", "gpm"),
    ("degree", "deg"),
    ("°", "deg"),
])
def test_normalize_uom(raw, expected):
    assert normalize_uom(raw) == expected, f"normalize_uom({raw!r}) should be {expected!r}"


def test_normalize_uom_none():
    assert normalize_uom(None) is None
    assert normalize_uom("") is None


# ── Decimal → fraction ────────────────────────────────────────────────────────

@pytest.mark.parametrize("decimal, expected", [
    (0.5,   "1/2"),
    (0.75,  "3/4"),
    (1.5,   "1-1/2"),
    (0.125, "1/8"),
    (0.25,  "1/4"),
    (0.375, "3/8"),
    (2.0,   "2"),
])
def test_decimal_to_fraction(decimal, expected):
    assert decimal_to_approved_fraction(decimal) == expected


# ── Dimension parsing ─────────────────────────────────────────────────────────

def test_parse_inch_dimension():
    val, uom = normalize_numeric_dimension("0.75 in")
    assert val == "3/4"
    assert uom == "in"
    assert format_value_with_uom(val, uom) == "3/4 in"


def test_parse_psi_dimension():
    val, uom = normalize_numeric_dimension("150 PSI")
    assert val == "150"
    assert uom == "psi"
    assert format_value_with_uom(val, uom) == "150 psi"


def test_format_value_with_uom_edge_cases():
    assert format_value_with_uom(None, None) is None
    assert format_value_with_uom("3/4", None) == "3/4"
    assert format_value_with_uom(None, "in") == "in"
