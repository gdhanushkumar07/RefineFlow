import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from pipeline.normalize import normalize_uom, decimal_to_approved_fraction, normalize_numeric_dimension, format_value_with_uom


def test_normalization():
    # Test UOM normalization
    assert normalize_uom("INCH") == "in"
    assert normalize_uom('"') == "in"
    assert normalize_uom("PSI") == "psi"
    assert normalize_uom("lbs.") == "lb"
    assert normalize_uom("feet") == "ft"

    # Test Decimal to Fraction conversion
    assert decimal_to_approved_fraction(0.5) == "1/2"
    assert decimal_to_approved_fraction(0.75) == "3/4"
    assert decimal_to_approved_fraction(1.5) == "1-1/2"
    assert decimal_to_approved_fraction(0.125) == "1/8"

    # Test dimension parsing & formatting
    val, uom = normalize_numeric_dimension("0.75 in")
    assert val == "3/4"
    assert uom == "in"
    assert format_value_with_uom(val, uom) == "3/4 in"

    val2, uom2 = normalize_numeric_dimension("150 PSI")
    assert val2 == "150"
    assert uom2 == "psi"
    assert format_value_with_uom(val2, uom2) == "150 psi"

    print("✅ All normalization tests passed successfully!")


if __name__ == "__main__":
    test_normalization()
