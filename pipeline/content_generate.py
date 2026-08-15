from typing import Dict, Any, Optional
from pydantic import BaseModel, Field


class GeneratedContent(BaseModel):
    product_name: str = Field(..., description="Product Title / Name")
    invoice_desc: str = Field(..., description="Short Invoice Description (max 40 chars)")
    mobile_desc: str = Field(..., description="Mobile Catalog Description (max 80 chars)")
    short_desc: str = Field(..., description="Short Description (max 120 chars)")
    long_desc1: Optional[str] = Field(default=None, description="Long Description")
    marketing_description: Optional[str] = Field(default=None, description="Free-text Marketing Description")


def smart_truncate(text: str, max_length: int) -> str:
    """
    Truncates text to max_length without breaking words.
    """
    if not text or len(text) <= max_length:
        return text

    truncated = text[:max_length].rstrip()
    if " " in truncated:
        truncated = truncated.rsplit(" ", 1)[0]
    return truncated.strip()


def generate_templated_content(record: Dict[str, Any]) -> GeneratedContent:
    """
    Stage 8 — Content Generator.
    Applies deterministic Unilog formula templates for Title, Invoice, Mobile, Short descriptions.
    """
    brand = (record.get("BRAND_NAME") or record.get("MANUFACTURER_NAME") or "").strip()
    mpn = (record.get("MANUFACTURER_PART_NUMBER") or record.get("Mfg_Part_Num") or "").strip()
    fitting_type = (record.get("Fitting Type") or record.get("Product Type") or "Fitting").strip()
    size = (record.get("Connection Size") or record.get("Nominal Size") or "").strip()
    material = (record.get("Material") or "").strip()
    conn_type = (record.get("Connection Type") or "").strip()

    # Product Title Formula
    title_parts = [brand, mpn, size, material, fitting_type, "Fitting" if "fitting" not in fitting_type.lower() else ""]
    title_raw = " ".join([p for p in title_parts if p]).strip()
    title_raw = " ".join(title_raw.split())  # collapse double spaces

    # Invoice Description Formula (max 40 chars)
    inv_parts = [brand, mpn, size, fitting_type]
    inv_raw = " ".join([p for p in inv_parts if p]).strip()
    invoice_desc = smart_truncate(inv_raw, max_length=40)

    # Mobile Description Formula (max 80 chars)
    mob_parts = [brand, mpn, size, material, fitting_type]
    mob_raw = " ".join([p for p in mob_parts if p]).strip()
    mobile_desc = smart_truncate(mob_raw, max_length=80)

    # Short Description Formula (max 120 chars)
    short_parts = [brand, mpn, size, material, conn_type, fitting_type, "Fitting" if "fitting" not in fitting_type.lower() else ""]
    short_raw = " ".join([p for p in short_parts if p]).strip()
    short_desc = smart_truncate(short_raw, max_length=120)

    # Long Description Formula
    long_desc = f"{title_raw}. Constructed from premium {material or 'industrial grade material'}, featuring {conn_type or 'standard'} connections and designed for reliable performance."

    return GeneratedContent(
        product_name=title_raw,
        invoice_desc=invoice_desc,
        mobile_desc=mobile_desc,
        short_desc=short_desc,
        long_desc1=long_desc,
        marketing_description=long_desc,
    )
