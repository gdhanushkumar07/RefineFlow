import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from pipeline.content_generate import generate_templated_content, smart_truncate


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
    print("Generated Content:", content)

    assert len(content.invoice_desc) <= 40
    assert len(content.mobile_desc) <= 80
    assert len(content.short_desc) <= 120
    assert "NIBCO" in content.product_name
    assert "C5807" in content.product_name

    print("✅ All content generation tests passed successfully!")


if __name__ == "__main__":
    test_content_generation()
