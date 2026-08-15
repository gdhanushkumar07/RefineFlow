import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from pipeline.content_generate import generate_templated_content, smart_truncate
from pipeline.evidence_retrieval import retrieve_manufacturer_evidence, is_valid_manufacturer_domain


def test_phase6_and_phase7():
    # Test Phase 6: Content Generator
    record = {
        "BRAND_NAME": "NIBCO",
        "MANUFACTURER_NAME": "NIBCO Inc",
        "MANUFACTURER_PART_NUMBER": "C5807",
        "Fitting Type": "Elbow",
        "Connection Size": "1/2 in",
        "Material": "Copper",
        "Connection Type": "C x C",
    }

    content = generate_templated_content(record)
    print("Content:", content)

    assert len(content.invoice_desc) <= 40
    assert len(content.mobile_desc) <= 80
    assert len(content.short_desc) <= 120
    assert len(content.item_features) > 0
    assert "NIBCO" in content.product_name

    # Test Phase 7: RAG Evidence Retrieval & Domain Locking
    # Marketplaces must be rejected
    assert not is_valid_manufacturer_domain("https://www.amazon.com/dp/B000123")
    assert not is_valid_manufacturer_domain("https://www.grainger.com/product/123")

    # Authoritative manufacturer site must pass
    assert is_valid_manufacturer_domain("https://www.nibco.com/valves", mfr_name="NIBCO Inc")

    evidence = retrieve_manufacturer_evidence("NIBCO Inc", "C5807", spec_sheet_url="https://www.nibco.com/specs/C5807.pdf")
    print("Evidence:", evidence)

    assert evidence.evidence_status == "verified"
    assert "nibco.com" in evidence.source_url
    assert len(evidence.chunks) >= 2

    print("✅ All Phase 6 and Phase 7 tests passed successfully!")


if __name__ == "__main__":
    test_phase6_and_phase7()
