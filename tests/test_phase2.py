"""tests/test_phase2.py — pytest-compatible tests for Stage 2 (Parser) + Stage 4 (Classifier)"""

import sys
import os
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from pipeline.parse import parse_product_description, parse_product_description_heuristic
from pipeline.classify import classify_fittings_product, VALID_CLASSPATH_SET

DESC_COPPER_ELBOW = "NIBCO C5807 1/2 in Copper Wrot Solder Pressure 90-Degree Elbow Fitting Pack of 10"
DESC_BRASS_VALVE  = "1/2 in Female NPT Brass Ball Valve 600 PSI"


# ── Parser tests ──────────────────────────────────────────────────────────────

def test_parser_mpn_preserved():
    hints = parse_product_description(DESC_COPPER_ELBOW, mfg_part_num="C5807")
    assert hints.mpn == "C5807"


def test_parser_product_type_elbow():
    hints = parse_product_description(DESC_COPPER_ELBOW, mfg_part_num="C5807")
    assert hints.product_type_guess == "Elbow"


def test_parser_material_copper():
    hints = parse_product_description(DESC_COPPER_ELBOW)
    assert hints.material_guess == "Copper"


def test_parser_connection_type_solder():
    hints = parse_product_description(DESC_COPPER_ELBOW)
    assert hints.connection_type_guess == "Solder"


def test_parser_pack_count():
    hints = parse_product_description(DESC_COPPER_ELBOW)
    assert hints.pack_count == "10"


def test_parser_dimensions_extracted():
    hints = parse_product_description(DESC_COPPER_ELBOW)
    dims = hints.dimensions_raw
    assert any("1/2" in d for d in dims)


def test_parser_valve_type():
    hints = parse_product_description(DESC_BRASS_VALVE)
    assert hints.product_type_guess == "Valve"


def test_parser_brass_material():
    hints = parse_product_description(DESC_BRASS_VALVE)
    assert hints.material_guess == "Brass"


def test_parser_npt_connection():
    hints = parse_product_description(DESC_BRASS_VALVE)
    assert hints.connection_type_guess in ("FNPT", "NPT")


def test_parser_pressure_rating():
    hints = parse_product_description(DESC_BRASS_VALVE)
    assert hints.pressure_guess is not None
    assert "600" in hints.pressure_guess


# ── Classifier tests ──────────────────────────────────────────────────────────

def test_classifier_copper_elbow_path():
    res = classify_fittings_product(DESC_COPPER_ELBOW)
    assert res.classpath in VALID_CLASSPATH_SET
    assert res.classpath == "PLUMBING > FITTINGS > COPPER FITTINGS"


def test_classifier_valve_path():
    res = classify_fittings_product(DESC_BRASS_VALVE)
    assert res.classpath in VALID_CLASSPATH_SET
    assert res.classpath == "PLUMBING > VALVES > PIPE VALVES"


def test_classifier_always_returns_valid_classpath():
    """Random or empty input must still return a valid classpath, never crash."""
    res = classify_fittings_product(None)
    assert res.classpath in VALID_CLASSPATH_SET

    res2 = classify_fittings_product("completely unrecognised gibberish xyz")
    assert res2.classpath in VALID_CLASSPATH_SET


def test_classifier_top_candidates_populated():
    res = classify_fittings_product(DESC_COPPER_ELBOW)
    assert len(res.top_candidates) > 0
