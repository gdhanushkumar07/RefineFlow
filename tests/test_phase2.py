import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from pipeline.parse import parse_product_description, parse_product_description_heuristic
from pipeline.classify import classify_fittings_product, VALID_CLASSPATH_SET


def test_phase2_parser_and_classification():
    # Test 1: Parser on Copper Elbow description
    desc1 = "NIBCO C5807 1/2 in Copper Wrot Solder Pressure 90-Degree Elbow Fitting Pack of 10"
    hints1 = parse_product_description(desc1, mfg_part_num="C5807")
    print("Hints 1:", hints1)

    assert hints1.mpn == "C5807"
    assert hints1.product_type_guess in ["Elbow", "90-Degree Elbow"]
    assert hints1.material_guess == "Copper"
    assert hints1.connection_type_guess == "Solder"
    assert hints1.pack_count == "10"
    assert "1/2 in" in hints1.dimensions_raw or '1/2"' in hints1.dimensions_raw or "1/2" in hints1.dimensions_raw

    # Test 2: Parser on Brass Valve description
    desc2 = "1/2 in Female NPT Brass Ball Valve 600 PSI"
    hints2 = parse_product_description(desc2)
    print("Hints 2:", hints2)

    assert hints2.product_type_guess in ["Valve", "Ball Valve"]
    assert hints2.material_guess == "Brass"
    assert hints2.connection_type_guess in ["FNPT", "NPT"]
    assert hints2.pressure_guess == "600 PSI"

    # Test 3: Classification on Copper Fittings description
    res1 = classify_fittings_product(desc1)
    print("Classification 1:", res1)

    assert res1.classpath in VALID_CLASSPATH_SET
    assert res1.classpath == "PLUMBING > FITTINGS > COPPER FITTINGS"
    assert len(res1.top_candidates) > 0

    # Test 4: Classification on Valve description
    res2 = classify_fittings_product(desc2)
    print("Classification 2:", res2)

    assert res2.classpath in VALID_CLASSPATH_SET
    assert res2.classpath == "PLUMBING > VALVES > PIPE VALVES"

    print("✅ All Phase 2 tests passed successfully!")


if __name__ == "__main__":
    test_phase2_parser_and_classification()
