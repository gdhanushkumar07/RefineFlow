"""tests/test_entity_resolution.py — pytest-compatible tests for pipeline.entity_resolution"""

import sys
import os
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from pipeline.entity_resolution import (
    EntityResolutionEngine,
    normalize_entity_string,
    extract_code_from_parentheses,
)

MASTER_MFRS = [
    {"name": "Rheem Manufacturing Company", "code": "RHEEM"},
    {"name": "Whirlpool Corporation",       "code": "WHIRL"},
    {"name": "Freud Inc",                   "code": "2435"},
    {"name": "Milwaukee Electric Tool Corp","code": "4031"},
]

MASTER_BRANDS = [
    {"name": "Rheem",       "code": "RHEEM_B"},
    {"name": "Frigidaire®", "code": "FRIG"},
    {"name": "Whirlpool®",  "code": "WHIRL_B"},
    {"name": "Milwaukee",   "code": "MILW_B"},
]


@pytest.fixture(scope="module")
def engine():
    return EntityResolutionEngine(master_mfrs=MASTER_MFRS, master_brands=MASTER_BRANDS)


def test_parentheses_code_extraction_exact(engine):
    """'Freud Inc (2435)' → exact name match + code extraction."""
    res = engine.resolve_entities(raw_mfr="Freud Inc (2435)", raw_brand=None)
    assert res.manufacturer_name == "Freud Inc"
    assert res.manufacturer_code == "2435"
    assert res.mfr_match_method in ("exact", "normalized")


def test_fuzzy_match_with_trademark_strip(engine):
    """Whirlpool Corp (fuzzy) and Whirlpool® brand (exact after strip)."""
    res = engine.resolve_entities(raw_mfr="Whirlpool Corp", raw_brand="Whirlpool")
    assert res.manufacturer_name == "Whirlpool Corporation"
    assert res.brand_name == "Whirlpool®"


def test_manufacturer_code_from_parentheses(engine):
    """Code embedded in raw mfr string should be preserved."""
    res = engine.resolve_entities(raw_mfr="Milwaukee Accessory (4031)", raw_brand="Milwaukee")
    assert res.manufacturer_code == "4031"


def test_brand_fallback_to_manufacturer(engine):
    """If brand is missing, brand should fall back to resolved manufacturer name."""
    no_brand_engine = EntityResolutionEngine()  # no master lists
    res = no_brand_engine.resolve_entities(raw_mfr="SomeMfr Inc", raw_brand=None)
    assert res.brand_name is not None


def test_normalize_entity_string():
    """Legal suffixes and trademark symbols should be stripped."""
    assert normalize_entity_string("NIBCO Inc®") == "nibco"
    assert normalize_entity_string("Whirlpool Corporation™") == "whirlpool"
    assert normalize_entity_string("Mueller Industries, Ltd.") == "mueller industries"


def test_extract_code_from_parentheses():
    name, code = extract_code_from_parentheses("Freud Inc (2435)")
    assert name == "Freud Inc"
    assert code == "2435"

    name2, code2 = extract_code_from_parentheses("No Code Here")
    assert name2 == "No Code Here"
    assert code2 is None
