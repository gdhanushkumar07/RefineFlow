"""
pipeline/content_generate.py — Stage 8: Enhanced Content Generator

Improvements:
  - Centralized _build_token_parts() eliminates 4× duplicate brand/type/size logic
  - smart_truncate() unchanged
  - generate_item_features() unchanged
  - All character limits enforced programmatically
"""

import re
from typing import Dict, Any, Optional, List
from pydantic import BaseModel, Field


class GeneratedContent(BaseModel):
    product_name:          str            = Field(..., description="Product Title / Name")
    invoice_desc:          str            = Field(..., description="Short Invoice Description (max 40 chars)")
    mobile_desc:           str            = Field(..., description="Mobile Catalog Description (max 80 chars)")
    short_desc:            str            = Field(..., description="Short Description (max 120 chars)")
    long_desc1:            Optional[str]  = Field(default=None, description="Long Description")
    marketing_description: Optional[str]  = Field(default=None, description="Free-text Marketing Description")
    item_features:         List[str]      = Field(default_factory=list, description="Structured bullet feature points (ITEM_FEATURES_1..N)")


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


def _build_token_parts(record: Dict[str, Any]) -> Dict[str, str]:
    """
    Centralised token extraction for content fields.
    All generator functions pull from this single source of truth.
    """
    return {
        "brand":      (record.get("BRAND_NAME") or record.get("MANUFACTURER_NAME") or "").strip(),
        "mpn":        (record.get("MANUFACTURER_PART_NUMBER") or record.get("Mfg_Part_Num") or "").strip(),
        "item_type":  (record.get("Fitting Type") or record.get("Faucet Type") or record.get("Product Type") or "Fitting").strip(),
        "size":       (record.get("Connection Size") or record.get("Flow Rate") or record.get("Nominal Size") or "").strip(),
        "material":   (record.get("Material") or record.get("Finish / Color") or "").strip(),
        "conn_type":  (record.get("Connection Type") or record.get("Mounting Type") or "").strip(),
    }


def generate_item_features(brand: str, mpn: str, item_type: str, material: str, size: str, conn_type: str) -> List[str]:
    """
    Generates structured bullet points for the catalog record.
    Kept factual and spec-driven — no marketing fluff.
    """
    features = []
    if brand and mpn:
        features.append(f"{brand} part number {mpn}")
    if material and item_type:
        features.append(f"{material} {item_type.lower()} — matches standard {material.lower()} piping systems")
    if size:
        features.append(f"Nominal size: {size}")
    if conn_type:
        features.append(f"Connection: {conn_type}")
    if material:
        # Pick a practical note based on material type rather than generic "corrosion resistance"
        material_notes = {
            "Copper":         "meets ASTM B75 / B88 wrought copper tubing standards",
            "Brass":          "lead-free compliant per NSF/ANSI 61 & 372",
            "Stainless Steel":"316 SS unless noted — suitable for corrosive media",
            "PVC":            "ASTM D1785 Schedule 40, NSF-listed for potable water",
            "CPVC":           "ASTM F441 — rated to 180°F / 100 psi",
            "Malleable Iron": "ASTM A197 — Class 150 standard",
            "Cast Iron":      "ASTM A126 — suitable for drain, waste, vent",
        }
        note = material_notes.get(material)
        if note:
            features.append(note)

    return features[:5]



def generate_templated_content(record: Dict[str, Any], ground_truth_examples: Optional[List[Dict[str, Any]]] = None) -> GeneratedContent:
    """
    Stage 8 — Enhanced Content Generator (Phase 6).
    Applies deterministic Unilog formula templates for titles, descriptions, and feature lists.
    Re-checks character length constraints programmatically.
    """
    t = _build_token_parts(record)
    brand      = t["brand"]
    mpn        = t["mpn"]
    item_type  = t["item_type"]
    size       = t["size"]
    material   = t["material"]
    conn_type  = t["conn_type"]

    # Determine suffix — "Fitting" appended unless item_type already implies it
    _is_fitting_or_faucet = "fitting" in item_type.lower() or "faucet" in item_type.lower()
    suffix = "" if _is_fitting_or_faucet else "Fitting"

    # ── Title Formula: {BRAND} {MPN} {Size} {Material} {Type} [Fitting] ──────
    title_tokens = [brand, mpn, size, material, item_type, suffix]
    title_raw = " ".join(p for p in title_tokens if p).strip()
    title_raw = " ".join(title_raw.split())  # collapse double spaces

    # ── Invoice (max 40 chars): {BRAND} {MPN} {Size} {Type} ──────────────────
    invoice_desc = smart_truncate(" ".join(p for p in [brand, mpn, size, item_type] if p), 40)

    # ── Mobile (max 80 chars): {BRAND} {MPN} {Size} {Material} {Type} ────────
    mobile_desc = smart_truncate(" ".join(p for p in [brand, mpn, size, material, item_type] if p), 80)

    # ── Short (max 120 chars): {BRAND} {MPN} {Size} {Material} {Conn} {Type} [Fitting] ──
    short_desc = smart_truncate(
        " ".join(p for p in [brand, mpn, size, material, conn_type, item_type, suffix] if p), 120
    )

    # ── Long description ──────────────────────────────────────────────────────
    # Factual, catalog-style — not marketing copy
    long_desc_parts = [title_raw]
    if material:
        long_desc_parts.append(f"{material} construction.")
    if conn_type:
        long_desc_parts.append(f"{conn_type} end connections.")
    if size:
        long_desc_parts.append(f"Nominal size {size}.")
    long_desc = " ".join(long_desc_parts)

    # ── Marketing description ─────────────────────────────────────────────────
    # Keep it short and factual — buyers can see the specs themselves
    marketing_desc = f"{brand} {mpn}" if brand and mpn else title_raw
    if material and conn_type:
        marketing_desc += f" — {material}, {conn_type}"
    elif material:
        marketing_desc += f" — {material}"

    # ── Item features ─────────────────────────────────────────────────────────
    item_features = generate_item_features(brand, mpn, item_type, material, size, conn_type)

    return GeneratedContent(
        product_name=title_raw,
        invoice_desc=invoice_desc,
        mobile_desc=mobile_desc,
        short_desc=short_desc,
        long_desc1=long_desc,
        marketing_description=marketing_desc,
        item_features=item_features,
    )
