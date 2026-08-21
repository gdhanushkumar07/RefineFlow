import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from pipeline.clean import clean_input_row
from pipeline.normalize import (
    normalize_uom,
    decimal_to_approved_fraction,
    normalize_numeric_dimension,
    normalize_connection_type,
    format_value_with_uom,
)
from pipeline.attribute_extraction import extract_fittings_attributes
from pipeline.content_generate import generate_templated_content, verify_content_consistency, GeneratedContent
from pipeline.validate import validate_enriched_product
from pipeline.run import ProductEnrichmentPipeline

pipeline = ProductEnrichmentPipeline()


def test_regression_dash_placeholder_cleaning():
    """Ensure single and double hyphens are treated as synthetic nulls and cleaned."""
    row = {
        "Mfg_Part_Num": "12345",
        "Part_Desc": "Test Description",
        "E1_Brand": "-- Unbranded --",
        "Unilog_Brand": "-",
        "DIB_Brand": "--",
        "Part_Manuf": "-"
    }
    cleaned = clean_input_row(row)
    assert cleaned.brand_candidate_raw is None
    assert cleaned.part_manuf is None


def test_regression_scoped_synonym_isolation():
    """Ensure material abbreviations like 'SS' do not get assigned to Fitting Type."""
    hints_mock = type("Hints", (), {"product_type_guess": None, "material_guess": None, "connection_type_guess": None, "dimensions_raw": []})()
    attrs = extract_fittings_attributes("Dishwasher SS Model 400", hints_mock)
    # Fitting type should fallback to Fitting, NOT Stainless Steel
    assert attrs["Fitting Type"].value == "Fitting"
    # Material should be Stainless Steel
    assert attrs["Material"].value == "Stainless Steel"


def test_regression_fraction_and_dot_dimensions():
    """Ensure .5", 0.500 in, 1-1/2" are normalized deterministically."""
    v1, u1 = normalize_numeric_dimension('.5"')
    assert v1 == "1/2"
    assert u1 == "in"

    v2, u2 = normalize_numeric_dimension("0.500 in")
    assert v2 == "1/2"
    assert u2 == "in"

    v3, u3 = normalize_numeric_dimension('1-1/2"')
    assert v3 == "1-1/2"
    assert u3 == "in"


def test_regression_char_limit_enforcement():
    """Ensure content generator strictly adheres to Unilog character limits."""
    long_record = {
        "BRAND_NAME": "Super Long Industrial Brand Name Incorporated Worldwide",
        "MANUFACTURER_PART_NUMBER": "EXTRA-LONG-MPN-1234567890",
        "Fitting Type": "90-Degree Elbow Fitting",
        "Connection Size": "1-1/2 in",
        "Material": "Galvanized Malleable Iron",
        "Connection Type": "FNPT x MNPT",
    }
    content = generate_templated_content(long_record)
    assert len(content.invoice_desc) <= 40
    assert len(content.mobile_desc) <= 80
    assert len(content.short_desc) <= 120


def test_regression_hallucination_detection():
    """Ensure claim consistency checker flags contradictory materials or specs."""
    record = {
        "BRAND_NAME": "NIBCO",
        "MANUFACTURER_PART_NUMBER": "C5807",
        "Fitting Type": "Elbow",
        "Connection Size": "1/2 in",
        "Material": "Copper",
        "Connection Type": "C x C",
    }
    # Bad generated content claiming Stainless Steel when record is Copper
    hallucinated = GeneratedContent(
        product_name="NIBCO C5807 1/2 in Stainless Steel Elbow",
        invoice_desc="NIBCO C5807 1/2 in Elbow",
        mobile_desc="NIBCO C5807 1/2 in Stainless Steel Elbow",
        short_desc="NIBCO C5807 1/2 in Stainless Steel Elbow Fitting",
    )
    passed, flags = verify_content_consistency(hallucinated, record)
    assert passed is False
    assert any("Stainless Steel" in f for f in flags)


def test_regression_pipeline_error_isolation():
    """Ensure malformed rows do not crash batch processing."""
    batch_input = [
        {"Mfg_Part_Num": "C5807", "Part_Desc": "NIBCO 1/2 in Copper Elbow", "Part_Manuf": "NIBCO Inc"},
        {"Mfg_Part_Num": None, "Part_Desc": None, "Part_Manuf": None},
        {"Mfg_Part_Num": "70-104", "Part_Desc": "Apollo 3/4 in Brass Valve", "Part_Manuf": "Apollo Valves"},
    ]
    res = pipeline.process_batch(batch_input)
    assert res["total_processed"] == 3
    assert len(res["records"]) == 3
    assert res["verified_count"] >= 2


if __name__ == "__main__":
    test_regression_dash_placeholder_cleaning()
    test_regression_scoped_synonym_isolation()
    test_regression_fraction_and_dot_dimensions()
    test_regression_char_limit_enforcement()
    test_regression_hallucination_detection()
    test_regression_pipeline_error_isolation()
    print("🌟 All Regression tests passed 100%!")
