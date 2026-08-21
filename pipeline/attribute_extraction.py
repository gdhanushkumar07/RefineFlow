import os
import json
import re
from typing import Dict, Any, Optional, List, Tuple
from pydantic import BaseModel, Field

from pipeline.parse import ParsedHints
from pipeline.normalize import (
    normalize_numeric_dimension,
    normalize_connection_type,
    format_value_with_uom,
    load_json_reference,
)


class ExtractedAttributeValue(BaseModel):
    value: Optional[str] = Field(default=None, description="Extracted & normalized attribute value")
    raw_token: Optional[str] = Field(default=None, description="Original matched token from raw description/evidence")
    uom: Optional[str] = Field(default=None, description="Normalized unit of measure")
    formatted_value: Optional[str] = Field(default=None, description="Value formatted with UOM")
    source: str = Field(default="description", description="Source label: 'description', 'evidence', 'master_data', 'parsed_hint', 'unmatched'")
    confidence: float = Field(default=0.90, description="Extraction confidence score (0.0 - 1.0)")
    is_valid_lov: bool = Field(default=True, description="True if value belongs to controlled LOV set")
    rule_applied: str = Field(default="Direct LOV match", description="Rule or normalizer applied")
    candidates: List[str] = Field(default_factory=list, description="Candidate values from controlled LOV")
    why_explanation: str = Field(default="", description="Explainable audit reasoning for this attribute value")


FITTINGS_LOV = load_json_reference("fittings_lov.json")

# Fallback LOV defaults
DEFAULT_LOVS = {
    "Fittings": {
        "Fitting Type": [
            "Elbow", "90-Degree Elbow", "45-Degree Elbow", "Street Elbow", "Reducing Elbow",
            "Tee", "Reducing Tee", "Bullhead Tee", "Coupling", "Reducing Coupling",
            "Adapter", "Male Adapter", "Female Adapter", "Bushing", "Hex Bushing",
            "Union", "Cap", "Plug", "Hex Plug", "Nipple", "Close Nipple", "Hex Nipple",
            "Cross", "Reducer", "Flange", "Valve", "Fitting"
        ],
        "Material": [
            "Copper", "Wrot Copper", "Bronze", "Brass", "Lead-Free Brass", "Yellow Brass", "Red Brass",
            "Stainless Steel", "Carbon Steel", "Malleable Iron", "Ductile Iron", "Cast Iron",
            "PVC", "CPVC", "PEX", "Polypropylene", "Steel"
        ],
        "Connection Type": [
            "FNPT x MNPT", "FNPT x FNPT", "MNPT x MNPT", "FNPT", "MNPT", "NPT",
            "Socket Weld", "Butt Weld", "Solder", "C x C", "Flanged", "Grooved",
            "Compression", "Push-to-Connect", "ProPress", "Threaded"
        ],
        "End Type": [
            "Male x Female", "Female x Female", "Male x Male", "Slip x Threaded", "Solder x Solder"
        ],
        "Pressure Rating": [
            "125 lb", "150 lb", "200 lb", "250 lb", "300 lb", "600 lb",
            "125 psi", "150 psi", "200 psi", "250 psi", "300 psi", "600 psi"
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

ACTIVE_FITTINGS_LOV = FITTINGS_LOV if "Fitting Type" in FITTINGS_LOV else DEFAULT_LOVS["Fittings"]
FTYPE_SYNONYMS = FITTINGS_LOV.get("Fitting_Type_Synonyms", {})
MAT_SYNONYMS = FITTINGS_LOV.get("Material_Synonyms", {})
CONN_SYNONYMS = FITTINGS_LOV.get("Connection_Type_Synonyms", {})
END_SYNONYMS = FITTINGS_LOV.get("End_Type_Synonyms", {})


def match_lov_or_synonym(desc: str, candidates: List[str], synonyms: Dict[str, str]) -> Tuple[Optional[str], Optional[str], str, float]:
    """
    Matches attribute tokens strictly against attribute candidates and attribute-specific synonyms.
    Returns (canonical_value, raw_matched_token, rule_applied, confidence).
    """
    if not desc:
        return None, None, "No description text", 0.0

    desc_lower = desc.lower()

    # 1. Check attribute-specific synonym phrases first (longest first)
    sorted_synonyms = sorted(synonyms.items(), key=lambda x: len(x[0]), reverse=True)
    for syn_phrase, canon_val in sorted_synonyms:
        if re.search(r"\b" + re.escape(syn_phrase) + r"\b", desc_lower):
            rule = f"Mapped synonym '{syn_phrase}' -> '{canon_val}' via controlled LOV"
            return canon_val, syn_phrase, rule, 0.96

    # 2. Check exact LOV candidates (longest candidates first)
    sorted_candidates = sorted(candidates, key=lambda x: len(x), reverse=True)
    for candidate in sorted_candidates:
        pattern = r"\b" + re.escape(candidate) + r"\b"
        match = re.search(pattern, desc, flags=re.IGNORECASE)
        if match:
            raw_match = match.group(0)
            rule = f"Exact match against master LOV candidate '{candidate}'"
            return candidate, raw_match, rule, 0.98

    return None, None, "No match in controlled vocabulary", 0.0


def extract_category_attributes(
    part_desc: Optional[str],
    hints: ParsedHints,
    category: str = "Fittings",
    evidence_extracted: Optional[Dict[str, str]] = None
) -> Dict[str, ExtractedAttributeValue]:
    """
    Stage 6 — LOV-Constrained Attribute Extractor with Full Explainability Tracing.
    Extracts core attributes constrained to controlled LOV sets and provides human-readable audit reasoning.
    """
    extracted: Dict[str, ExtractedAttributeValue] = {}
    desc = part_desc or ""

    if "faucet" in category.lower() or "faucet" in desc.lower():
        # FAUCETS CATEGORY EXTRACTION
        faucets_lov = DEFAULT_LOVS["Faucets"]

        faucet_type, raw_ft, ft_rule, f_conf = match_lov_or_synonym(desc, faucets_lov["Faucet Type"], {})
        faucet_type = faucet_type or "Kitchen Faucet"
        extracted["Faucet Type"] = ExtractedAttributeValue(
            value=faucet_type,
            raw_token=raw_ft or "default",
            source="description" if f_conf > 0 else "parsed_hint",
            confidence=f_conf if f_conf > 0 else 0.80,
            is_valid_lov=faucet_type in faucets_lov["Faucet Type"],
            rule_applied=ft_rule if f_conf > 0 else "Category default fallback",
            candidates=faucets_lov["Faucet Type"][:5],
            why_explanation=f"Selected '{faucet_type}' based on: {ft_rule}"
        )

        finish, raw_fin, fin_rule, fin_conf = match_lov_or_synonym(desc, faucets_lov["Finish / Color"], {})
        extracted["Finish / Color"] = ExtractedAttributeValue(
            value=finish,
            raw_token=raw_fin,
            source="description" if finish else "unmatched",
            confidence=fin_conf if finish else 0.0,
            is_valid_lov=(finish in faucets_lov["Finish / Color"]) if finish else True,
            rule_applied=fin_rule if finish else "Not specified in input",
            candidates=faucets_lov["Finish / Color"][:5],
            why_explanation=f"Finish determined as '{finish}' ({fin_rule})" if finish else "No finish mentioned in raw text."
        )

        mount, raw_m, m_rule, m_conf = match_lov_or_synonym(desc, faucets_lov["Mounting Type"], {})
        extracted["Mounting Type"] = ExtractedAttributeValue(
            value=mount,
            raw_token=raw_m,
            source="description" if mount else "unmatched",
            confidence=m_conf if mount else 0.0,
            is_valid_lov=(mount in faucets_lov["Mounting Type"]) if mount else True,
            rule_applied=m_rule if mount else "Not specified in input",
            candidates=faucets_lov["Mounting Type"][:5],
            why_explanation=f"Mounting determined as '{mount}' ({m_rule})" if mount else "No mounting type found."
        )

        # Flow Rate
        flow_match = re.search(r"\b(\d+(?:\.\d+)?)\s*(?:gpm|GPM)\b", desc)
        flow_val = f"{flow_match.group(1)} gpm" if flow_match else None
        extracted["Flow Rate"] = ExtractedAttributeValue(
            value=flow_val,
            raw_token=flow_match.group(0) if flow_match else None,
            uom="gpm",
            formatted_value=flow_val,
            source="description" if flow_val else "unmatched",
            confidence=0.95 if flow_val else 0.0,
            is_valid_lov=True,
            rule_applied="Unilog standard GPM flow rate regex" if flow_val else "Not specified",
            candidates=faucets_lov["Flow Rate"],
            why_explanation=f"Flow rate extracted as '{flow_val}' with standard Unilog 'gpm' unit." if flow_val else "No flow rate specified."
        )

        return extracted

    # FITTINGS CATEGORY EXTRACTION (PRIMARY DEMO CATEGORY)
    fittings_lov = ACTIVE_FITTINGS_LOV

    # 1. Fitting Type
    ftype_val, ftype_raw, ftype_rule, ftype_conf = match_lov_or_synonym(
        desc, fittings_lov.get("Fitting Type", []), FTYPE_SYNONYMS
    )
    if not ftype_val and hints.product_type_guess:
        if hints.product_type_guess in fittings_lov.get("Fitting Type", []):
            ftype_val = hints.product_type_guess
            ftype_raw = hints.product_type_guess
            ftype_rule = "Parsed hint matched LOV candidate"
            ftype_conf = 0.85
    if not ftype_val:
        ftype_val = "Fitting"
        ftype_raw = "default"
        ftype_rule = "General Fittings fallback"
        ftype_conf = 0.70

    extracted["Fitting Type"] = ExtractedAttributeValue(
        value=ftype_val,
        raw_token=ftype_raw,
        source="description" if ftype_conf >= 0.90 else "parsed_hint",
        confidence=ftype_conf,
        is_valid_lov=ftype_val in fittings_lov.get("Fitting Type", [ftype_val]),
        rule_applied=ftype_rule,
        candidates=fittings_lov.get("Fitting Type", [])[:6],
        why_explanation=f"Derived from token '{ftype_raw}' ({ftype_rule}). Validated against Fittings LOV domain."
    )

    # 2. Material
    mat_val, mat_raw, mat_rule, mat_conf = match_lov_or_synonym(
        desc, fittings_lov.get("Material", []), MAT_SYNONYMS
    )
    if not mat_val and hints.material_guess:
        if hints.material_guess in fittings_lov.get("Material", []):
            mat_val = hints.material_guess
            mat_raw = hints.material_guess
            mat_rule = "Parsed material hint matched LOV"
            mat_conf = 0.85

    extracted["Material"] = ExtractedAttributeValue(
        value=mat_val,
        raw_token=mat_raw,
        source="description" if mat_val else "unmatched",
        confidence=mat_conf,
        is_valid_lov=(mat_val in fittings_lov.get("Material", [])) if mat_val else True,
        rule_applied=mat_rule if mat_val else "Not specified",
        candidates=fittings_lov.get("Material", [])[:6],
        why_explanation=f"Derived from token '{mat_raw}' ({mat_rule}). Validated against master materials." if mat_val else "No material keyword found in catalog description."
    )

    # 3. Connection Type
    conn_val, conn_raw, conn_rule, conn_conf = match_lov_or_synonym(
        desc, fittings_lov.get("Connection Type", []), CONN_SYNONYMS
    )
    if not conn_val and hints.connection_type_guess:
        norm_c = normalize_connection_type(hints.connection_type_guess)
        if norm_c in fittings_lov.get("Connection Type", []):
            conn_val = norm_c
            conn_raw = hints.connection_type_guess
            conn_rule = "Parsed connection hint normalized via LOV"
            conn_conf = 0.85

    extracted["Connection Type"] = ExtractedAttributeValue(
        value=conn_val,
        raw_token=conn_raw,
        source="description" if conn_val else "unmatched",
        confidence=conn_conf,
        is_valid_lov=(conn_val in fittings_lov.get("Connection Type", [])) if conn_val else True,
        rule_applied=conn_rule if conn_val else "Not specified",
        candidates=fittings_lov.get("Connection Type", [])[:6],
        why_explanation=f"Derived from token '{conn_raw}' ({conn_rule}). Standardized to Unilog canonical connection syntax." if conn_val else "No connection type specified."
    )

    # 4. Connection Size
    size_raw = hints.dimensions_raw[0] if hints.dimensions_raw else None
    if not size_raw and desc:
        size_match = re.search(r"\b(\d+(?:/\d+)?(?:\.\d+)?)\s*(?:\"|in|inch|inches)\b", desc, flags=re.IGNORECASE)
        if size_match:
            size_raw = size_match.group(0)

    val_norm, uom_norm = normalize_numeric_dimension(size_raw, default_uom="in")
    fmt_val = format_value_with_uom(val_norm, uom_norm)

    size_rule = f"Normalized raw dimension '{size_raw}' -> '{fmt_val}' via Unilog fraction & UOM standard" if size_raw else "Not specified"
    extracted["Connection Size"] = ExtractedAttributeValue(
        value=val_norm,
        raw_token=size_raw,
        uom=uom_norm,
        formatted_value=fmt_val,
        source="description" if size_raw else "unmatched",
        confidence=0.98 if size_raw else 0.0,
        is_valid_lov=True,
        rule_applied=size_rule,
        candidates=["1/4 in", "3/8 in", "1/2 in", "3/4 in", "1 in", "1-1/4 in", "1-1/2 in", "2 in"],
        why_explanation=size_rule
    )

    # 5. Pressure Rating
    pressure_val = None
    pressure_uom = None
    press_raw = None
    press_match = re.search(r"\b(\d+)\s*(?:#|lb|lbs|psi|class)\b", desc, flags=re.IGNORECASE)
    if press_match:
        press_raw = press_match.group(0)
        pressure_val, pressure_uom = normalize_numeric_dimension(press_raw, default_uom="lb")

    fmt_press = format_value_with_uom(pressure_val, pressure_uom)
    press_rule = f"Normalized pressure token '{press_raw}' -> '{fmt_press}'" if press_raw else "Not specified"

    extracted["Pressure Rating"] = ExtractedAttributeValue(
        value=pressure_val,
        raw_token=press_raw,
        uom=pressure_uom,
        formatted_value=fmt_press,
        source="description" if pressure_val else "unmatched",
        confidence=0.95 if pressure_val else 0.0,
        is_valid_lov=True,
        rule_applied=press_rule,
        candidates=fittings_lov.get("Pressure Rating", [])[:6],
        why_explanation=press_rule if pressure_val else "No pressure rating found in raw text."
    )

    # 6. End Type
    end_type_val, end_raw, end_rule, end_conf = match_lov_or_synonym(
        desc, fittings_lov.get("End Type", []), END_SYNONYMS
    )
    extracted["End Type"] = ExtractedAttributeValue(
        value=end_type_val,
        raw_token=end_raw,
        source="description" if end_type_val else "unmatched",
        confidence=end_conf,
        is_valid_lov=(end_type_val in fittings_lov.get("End Type", [])) if end_type_val else True,
        rule_applied=end_rule if end_type_val else "Not specified",
        candidates=fittings_lov.get("End Type", []),
        why_explanation=f"Matched end geometry '{end_raw}' -> '{end_type_val}'" if end_type_val else "No end type specified."
    )

    return extracted


def extract_fittings_attributes(part_desc: Optional[str], hints: ParsedHints) -> Dict[str, ExtractedAttributeValue]:
    return extract_category_attributes(part_desc, hints, category="Fittings")
