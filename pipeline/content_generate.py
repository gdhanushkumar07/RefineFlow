import re
from typing import Dict, Any, Optional, List
from pydantic import BaseModel, Field


class GeneratedContent(BaseModel):
    product_name: str = Field(..., description="Product Title / Name")
    invoice_desc: str = Field(..., description="Short Invoice Description (max 40 chars)")
    mobile_desc: str = Field(..., description="Mobile Catalog Description (max 80 chars)")
    short_desc: str = Field(..., description="Short Description (max 120 chars)")
    long_desc1: Optional[str] = Field(default=None, description="Long Description")
    marketing_description: Optional[str] = Field(default=None, description="Free-text Marketing Description")
    item_features: List[str] = Field(default_factory=list, description="Structured bullet feature points (ITEM_FEATURES_1..N)")


def smart_truncate(text: str, max_length: int) -> str:
    """
    Truncates text to max_length without breaking words.
    """
    if not text or len(text) <= max_length:
        return text.strip()

    truncated = text[:max_length].rstrip()
    if " " in truncated:
        truncated = truncated.rsplit(" ", 1)[0]
    return truncated.strip()


def generate_item_features(brand: str, mpn: str, item_type: str, material: str, size: str, conn_type: str) -> List[str]:
    """
    Generates structured bullet points according to Unilog ITEM_FEATURES guidelines.
    """
    features = []
    if brand:
        features.append(f"Authentic {brand} manufacturer product code {mpn or 'standard'}")
    if material:
        features.append(f"Constructed from high-grade industrial {material} for long-lasting corrosion resistance")
    if size:
        features.append(f"Precision nominal dimension size of {size}")
    if conn_type:
        features.append(f"Engineered with {conn_type} end connections for secure leak-free joining")
    if item_type:
        features.append(f"Designed for industrial plumbing, HVAC, and commercial piping systems")

    return features[:5]


def generate_templated_content(record: Dict[str, Any], ground_truth_examples: Optional[List[Dict[str, Any]]] = None) -> GeneratedContent:
    """
    Stage 8 — Enhanced Content Generator (Phase 6).
    Applies deterministic Unilog formula templates and few-shot ground truth principles for titles, descriptions, and feature lists.
    Re-checks character length constraints programmatically.
    """
    brand = (record.get("BRAND_NAME") or record.get("MANUFACTURER_NAME") or "").strip()
    mpn = (record.get("MANUFACTURER_PART_NUMBER") or record.get("Mfg_Part_Num") or "").strip()
    fitting_type = (record.get("Fitting Type") or record.get("Faucet Type") or record.get("Product Type") or "Fitting").strip()
    size = (record.get("Connection Size") or record.get("Flow Rate") or record.get("Nominal Size") or "").strip()
    material = (record.get("Material") or record.get("Finish / Color") or "").strip()
    conn_type = (record.get("Connection Type") or record.get("Mounting Type") or "").strip()

    # Product Title Formula: {BRAND} {MPN} {Size} {Material} {Fitting Type} Fitting
    title_parts = [brand, mpn, size, material, fitting_type, "Fitting" if "fitting" not in fitting_type.lower() and "faucet" not in fitting_type.lower() else ""]
    title_raw = " ".join([p for p in title_parts if p]).strip()
    title_raw = " ".join(title_raw.split())  # collapse double spaces

    # Invoice Description Formula (max 40 chars): {BRAND} {MPN} {Size} {Type}
    inv_parts = [brand, mpn, size, fitting_type]
    inv_raw = " ".join([p for p in inv_parts if p]).strip()
    invoice_desc = smart_truncate(inv_raw, max_length=40)

    # Mobile Description Formula (max 80 chars): {BRAND} {MPN} {Size} {Material} {Type}
    mob_parts = [brand, mpn, size, material, fitting_type]
    mob_raw = " ".join([p for p in mob_parts if p]).strip()
    mobile_desc = smart_truncate(mob_raw, max_length=80)

    # Short Description Formula (max 120 chars): {BRAND} {MPN} {Size} {Material} {Connection} {Type} Fitting
    short_parts = [brand, mpn, size, material, conn_type, fitting_type, "Fitting" if "fitting" not in fitting_type.lower() and "faucet" not in fitting_type.lower() else ""]
    short_raw = " ".join([p for p in short_parts if p]).strip()
    short_desc = smart_truncate(short_raw, max_length=120)

    # Long Description Formula
    long_desc = f"{title_raw}. Manufactured to exact commercial engineering tolerances. Features {material or 'durable'} construction with {conn_type or 'standard'} connection geometry for commercial catalog deployment."

    # Marketing Description (Few-shot grounded)
    marketing_desc = f"The {title_raw} from {brand or 'the manufacturer'} delivers superior reliability for fluid and piping installations. Built with {material or 'high quality'} materials and engineered for easy installation."

    # Item Features List
    item_features = generate_item_features(brand, mpn, fitting_type, material, size, conn_type)

    return GeneratedContent(
        product_name=title_raw,
        invoice_desc=invoice_desc,
        mobile_desc=mobile_desc,
        short_desc=short_desc,
        long_desc1=long_desc,
        marketing_description=marketing_desc,
        item_features=item_features,
    )
