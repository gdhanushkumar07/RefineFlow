import sys
import os

# Ensure project root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from pipeline.clean import clean_input_row, clean_text_field


def test_clean_input_row():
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
    assert cleaned.e1_brand is None
    assert cleaned.unilog_brand is None
    assert cleaned.dib_brand == "HEWLETT-PACKARD"
    assert cleaned.part_manuf == "HP INC"
    assert cleaned.brand_candidate_raw == "HEWLETT-PACKARD"
    print("✅ All clean_input_row tests passed!")


if __name__ == "__main__":
    test_clean_input_row()
