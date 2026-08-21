import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from pipeline.normalize import (
    normalize_uom,
    decimal_to_approved_fraction,
    normalize_numeric_dimension,
    normalize_connection_type,
    format_value_with_uom,
)


def test_normalization():
    # Test UOM normalization
    assert normalize_uom("INCH") == "in"
    assert normalize_uom('"') == "in"
    assert normalize_uom("PSI") == "psi"
    assert normalize_uom("lbs.") == "lb"
    assert normalize_uom("feet") == "ft"
    assert normalize_uom("#") == "lb"

    # Test Decimal to Fraction conversion
    assert decimal_to_approved_fraction(0.5) == "1/2"
    assert decimal_to_approved_fraction(0.75) == "3/4"
    assert decimal_to_approved_fraction(1.5) == "1-1/2"
    assert decimal_to_approved_fraction(0.125) == "1/8"
    assert decimal_to_approved_fraction(0.500) == "1/2"

    # Test dimension parsing & formatting with edge cases
    val, uom = normalize_numeric_dimension("0.75 in")
    assert val == "3/4"
    assert uom == "in"
    assert format_value_with_uom(val, uom) == "3/4 in"

    val_dot5, uom_dot5 = normalize_numeric_dimension('.5"')
    assert val_dot5 == "1/2"
    assert uom_dot5 == "in"
    assert format_value_with_uom(val_dot5, uom_dot5) == "1/2 in"

    val_500, uom_500 = normalize_numeric_dimension("0.500 in")
    assert val_500 == "1/2"
    assert uom_500 == "in"

    val2, uom2 = normalize_numeric_dimension("150 PSI")
    assert val2 == "150"
    assert uom2 == "psi"
    assert format_value_with_uom(val2, uom2) == "150 psi"

    # Test Connection type normalization
    assert normalize_connection_type("fpt") == "FNPT"
    assert normalize_connection_type("mpt") == "MNPT"
    assert normalize_connection_type("fpt x mpt") == "FNPT x MNPT"
    assert normalize_connection_type("c x c") == "Solder"
    assert normalize_connection_type("sweat") == "Solder"

    print("✅ All normalization edge case tests passed successfully!")


if __name__ == "__main__":
    test_normalization()
