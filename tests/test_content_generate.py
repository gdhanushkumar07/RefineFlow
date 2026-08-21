import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from pipeline.content_generate import generate_templated_content, verify_content_consistency, GeneratedContent, smart_truncate


def test_content_generation():
    record = {
        "BRAND_NAME": "NIBCO",
        "MANUFACTURER_PART_NUMBER": "C5807",
        "Fitting Type": "Elbow",
        "Connection Size": "1/2 in",
        "Material": "Copper",
        "Connection Type": "C x C",
    }

    content = generate_templated_content(record)

    assert len(content.invoice_desc) <= 40
    assert len(content.mobile_desc) <= 80
    assert len(content.short_desc) <= 120
    assert "NIBCO" in content.product_name
    assert "C5807" in content.product_name
    assert content.consistency_passed is True

    # Test Hallucination / Consistency detection
    hallucinated_content = GeneratedContent(
        product_name="NIBCO C5807 1/2 in Stainless Steel Elbow",
        invoice_desc="NIBCO C5807 1/2 in Elbow",
        mobile_desc="NIBCO C5807 1/2 in Stainless Steel Elbow",
        short_desc="NIBCO C5807 1/2 in Stainless Steel Elbow Fitting",
    )
    passed, flags = verify_content_consistency(hallucinated_content, record)
    assert passed is False
    assert any("Stainless Steel" in f for f in flags)

    print("✅ All content generation & hallucination detection tests passed successfully!")


if __name__ == "__main__":
    test_content_generation()
