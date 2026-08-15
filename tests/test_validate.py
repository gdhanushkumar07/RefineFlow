import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from pipeline.validate import validate_enriched_product


def test_validation_engine():
    # Complete valid record
    good_record = {
        "MANUFACTURER_NAME": "NIBCO",
        "BRAND_NAME": "NIBCO",
        "MANUFACTURER_PART_NUMBER": "C5807",
        "Classpath": "PLUMBING > FITTINGS > PIPE FITTINGS",
        "Fitting Type": "Elbow",
        "Connection Type": "C x C",
        "Connection Size": "1/2 in",
        "Material": "Copper",
        "INVOICE_DESC": "NIBCO C5807 1/2 in Copper Elbow",
        "MOBILE_DESC": "NIBCO C5807 1/2 in Copper 90-Deg Pressure Elbow",
        "SHORT_DESC": "NIBCO C5807 1/2 in Copper Wrot Solder Pressure 90-Degree Elbow Fitting",
        "evidence_status": "verified",
    }

    attributes_meta = {
        "Fitting Type": {"value": "Elbow", "is_valid_lov": True, "source": "evidence"},
        "Connection Size": {"value": "1/2 in", "is_valid_lov": True, "source": "evidence"},
        "Material": {"value": "Copper", "is_valid_lov": True, "source": "evidence"},
    }

    report1 = validate_enriched_product(good_record, attributes_meta)
    print("Report 1 (Good):", report1)
    assert report1.status == "VERIFIED"
    assert report1.quality_score >= 85.0

    # Incomplete record missing fields
    bad_record = {
        "MANUFACTURER_NAME": "NIBCO",
        "INVOICE_DESC": "This description is intentionally made way too long to violate the 40 character limit constraint for invoice descriptions",
    }

    report2 = validate_enriched_product(bad_record)
    print("Report 2 (Bad):", report2)
    assert report2.status == "HUMAN_REVIEW_REQUIRED"
    assert len(report2.reasons) > 0

    print("✅ All validation engine tests passed successfully!")


if __name__ == "__main__":
    test_validation_engine()
