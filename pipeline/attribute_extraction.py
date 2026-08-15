import re
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field

from pipeline.parse import ParsedHints
from pipeline.normalize import normalize_numeric_dimension, format_value_with_uom


class ExtractedAttributeValue(BaseModel):
    value: Optional[str] = Field(default=None, description="Extracted & normalized attribute value")
    uom: Optional[str] = Field(default=None, description="Normalized unit of measure")
    formatted_value: Optional[str] = Field(default=None, description="Value formatted with UOM")
    source: str = Field(default="description", description="Source label: 'description', 'evidence', 'master_data'")
    is_valid_lov: bool = Field(default=True, description="True if value belongs to controlled LOV set")


# Closed List of Values (LOV) for Fittings & Faucets
CATEGORY_LOVS = {
    "Fittings": {
        "Fitting Type": [
            "Elbow", "Tee", "Coupling", "Nipple", "Adapter", "Bushing", "Union",
            "Cap", "Plug", "Cross", "Reducer", "Flange", "Street Elbow", "Reducing Tee", "Fitting"
        ],
        "Material": [
            "Stainless Steel", "Carbon Steel", "Malleable Iron", "Ductile Iron",
            "Cast Iron", "Brass", "Bronze", "Copper", "PVC", "CPVC", "PEX", "Polypropylene", "Steel"
        ],
        "Connection Type": [
            "FNPT x MNPT", "FNPT x FNPT", "MNPT x MNPT", "Socket Weld", "Butt Weld",
            "Threaded", "Solder", "C x C", "Flanged", "Grooved", "Compression", "Push-to-Connect"
        ],
        "End Type": [
            "Male x Female", "Female x Female", "Male x Male", "Slip x Threaded", "Solder x Solder"
        ]
    },
    "Faucets": {
        "Faucet Type": [
            "Pull-Down", "Pull-Out", "Touchless", "Single Handle", "Centerset",
            "Widespread", "Commercial", "Metering", "Gooseneck", "Lavatory Faucet", "Kitchen Faucet"
        ],
        "Mounting Type": [
            "Deck Mount", "Wall Mount", "Single Hole", "3-Hole", "4-Hole"
        ],
        "Finish / Color": [
            "Chrome", "Brushed Nickel", "Matte Black", "Oil Rubbed Bronze",
            "Stainless Steel", "Polished Brass", "White"
        ],
        "Flow Rate": [
            "0.5 gpm", "1.0 gpm", "1.2 gpm", "1.5 gpm", "1.8 gpm", "2.2 gpm"
        ],
        "Number of Handles": [
            "1", "2", "Touchless", "Hands-Free"
        ]
    }
}


def extract_lov_attribute(desc: str, attr_label: str, candidates: list) -> Optional[str]:
    """
    Extracts attribute value constrained strictly to candidate LOV list.
    """
    for candidate in candidates:
        pattern = r"\b" + re.escape(candidate) + r"\b"
        if re.search(pattern, desc, flags=re.IGNORECASE):
            return candidate
    return None


def extract_category_attributes(part_desc: Optional[str], hints: ParsedHints, category: str = "Fittings") -> Dict[str, ExtractedAttributeValue]:
    """
    Stage 6 — LOV-Constrained Attribute Extractor.
    Extracts core attributes for Fittings or Faucets category and validates against LOV bounds.
    """
    extracted: Dict[str, ExtractedAttributeValue] = {}
    desc = part_desc or ""

    if "faucet" in category.lower() or "faucet" in desc.lower():
        # FAUCETS CATEGORY EXTRACTION
        faucets_lov = CATEGORY_LOVS["Faucets"]

        faucet_type = extract_lov_attribute(desc, "Faucet Type", faucets_lov["Faucet Type"]) or "Faucet"
        extracted["Faucet Type"] = ExtractedAttributeValue(
            value=faucet_type,
            source="description" if desc else "parsed_hint",
            is_valid_lov=faucet_type in faucets_lov["Faucet Type"]
        )

        finish = extract_lov_attribute(desc, "Finish / Color", faucets_lov["Finish / Color"])
        extracted["Finish / Color"] = ExtractedAttributeValue(
            value=finish,
            source="description" if finish else "unmatched",
            is_valid_lov=finish in faucets_lov["Finish / Color"] if finish else True
        )

        mount = extract_lov_attribute(desc, "Mounting Type", faucets_lov["Mounting Type"])
        extracted["Mounting Type"] = ExtractedAttributeValue(
            value=mount,
            source="description" if mount else "unmatched",
            is_valid_lov=mount in faucets_lov["Mounting Type"] if mount else True
        )

        # Flow Rate (e.g. 1.5 GPM, 1.2 gpm)
        flow_match = re.search(r"\b(\d+(?:\.\d+)?)\s*(?:gpm|GPM)\b", desc)
        flow_val = f"{flow_match.group(1)} gpm" if flow_match else None
        extracted["Flow Rate"] = ExtractedAttributeValue(
            value=flow_val,
            uom="gpm",
            formatted_value=flow_val,
            source="description" if flow_val else "unmatched",
            is_valid_lov=flow_val in faucets_lov["Flow Rate"] if flow_val else True
        )

        return extracted

    # FITTINGS CATEGORY EXTRACTION (DEFAULT)
    fittings_lov = CATEGORY_LOVS["Fittings"]

    fitting_type_val = extract_lov_attribute(desc, "Fitting Type", fittings_lov["Fitting Type"]) or hints.product_type_guess or "Fitting"
    extracted["Fitting Type"] = ExtractedAttributeValue(
        value=fitting_type_val,
        source="description" if desc else "parsed_hint",
        is_valid_lov=(fitting_type_val in fittings_lov["Fitting Type"]) if fitting_type_val else True
    )

    material_val = extract_lov_attribute(desc, "Material", fittings_lov["Material"]) or hints.material_guess
    extracted["Material"] = ExtractedAttributeValue(
        value=material_val,
        source="description" if material_val else "unmatched",
        is_valid_lov=(material_val in fittings_lov["Material"]) if material_val else True
    )

    conn_val = extract_lov_attribute(desc, "Connection Type", fittings_lov["Connection Type"]) or hints.connection_type_guess
    extracted["Connection Type"] = ExtractedAttributeValue(
        value=conn_val,
        source="description" if conn_val else "unmatched",
        is_valid_lov=(conn_val in fittings_lov["Connection Type"]) if conn_val else True
    )

    size_raw = hints.dimensions_raw[0] if hints.dimensions_raw else None
    if not size_raw and desc:
        size_match = re.search(r"\b(\d+(?:/\d+)?(?:\.\d+)?)\s*(?:\"|in|inch|inches)\b", desc, flags=re.IGNORECASE)
        if size_match:
            size_raw = size_match.group(0)

    val_norm, uom_norm = normalize_numeric_dimension(size_raw, default_uom="in")
    fmt_val = format_value_with_uom(val_norm, uom_norm)

    extracted["Connection Size"] = ExtractedAttributeValue(
        value=val_norm,
        uom=uom_norm,
        formatted_value=fmt_val,
        source="description" if size_raw else "unmatched",
        is_valid_lov=True
    )

    pressure_val = None
    pressure_uom = None
    press_match = re.search(r"\b(\d+)\s*(?:#|lb|lbs|psi|class)\b", desc, flags=re.IGNORECASE)
    if press_match:
        pressure_val, pressure_uom = normalize_numeric_dimension(press_match.group(0), default_uom="lb")

    fmt_press = format_value_with_uom(pressure_val, pressure_uom)
    extracted["Pressure Rating"] = ExtractedAttributeValue(
        value=pressure_val,
        uom=pressure_uom,
        formatted_value=fmt_press,
        source="description" if pressure_val else "unmatched",
        is_valid_lov=True
    )

    return extracted


def extract_fittings_attributes(part_desc: Optional[str], hints: ParsedHints) -> Dict[str, ExtractedAttributeValue]:
    return extract_category_attributes(part_desc, hints, category="Fittings")
