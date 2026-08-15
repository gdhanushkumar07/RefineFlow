import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from pipeline.entity_resolution import EntityResolutionEngine, normalize_entity_string, extract_code_from_parentheses


def test_entity_resolution():
    # Master directory seed
    master_mfrs = [
        {"name": "Rheem Manufacturing Company", "code": "RHEEM"},
        {"name": "Whirlpool Corporation", "code": "WHIRL"},
        {"name": "Freud Inc", "code": "2435"},
        {"name": "Milwaukee Electric Tool Corp", "code": "4031"},
    ]

    master_brands = [
        {"name": "Rheem", "code": "RHEEM_B"},
        {"name": "Frigidaire®", "code": "FRIG"},
        {"name": "Whirlpool®", "code": "WHIRL_B"},
        {"name": "Milwaukee", "code": "MILW_B"},
    ]

    engine = EntityResolutionEngine(master_mfrs=master_mfrs, master_brands=master_brands)

    # Test 1: Parentheses code extraction + exact match
    res1 = engine.resolve_entities(raw_mfr="Freud Inc (2435)", raw_brand=None)
    assert res1.manufacturer_name == "Freud Inc"
    assert res1.manufacturer_code == "2435"
    assert res1.mfr_match_method in ["exact", "normalized"]
    print("Test 1 passed:", res1)

    # Test 2: Fuzzy match with trademark symbol stripping
    res2 = engine.resolve_entities(raw_mfr="Whirlpool Corp", raw_brand="Whirlpool")
    assert res2.manufacturer_name == "Whirlpool Corporation"
    assert res2.brand_name == "Whirlpool®"
    print("Test 2 passed:", res2)

    # Test 3: Raw string with codes
    res3 = engine.resolve_entities(raw_mfr="Milwaukee Accessory (4031)", raw_brand="Milwaukee")
    assert res3.manufacturer_code == "4031"
    print("Test 3 passed:", res3)

    print("✅ All Entity Resolution tests passed successfully!")


if __name__ == "__main__":
    test_entity_resolution()
