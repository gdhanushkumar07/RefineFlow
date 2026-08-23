import os
import json
import re
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from dotenv import load_dotenv

load_dotenv()


class ParsedHints(BaseModel):
    mpn: Optional[str] = Field(default=None, description="Extracted Manufacturer Part Number (MPN)")
    brand_guess: Optional[str] = Field(default=None, description="Parsed Brand Token")
    product_type_guess: Optional[str] = Field(default=None, description="Parsed Product/Fitting Type Token")
    material_guess: Optional[str] = Field(default=None, description="Parsed Material Token")
    connection_type_guess: Optional[str] = Field(default=None, description="Parsed Connection Type Token")
    dimensions_raw: List[str] = Field(default_factory=list, description="Raw Dimension/Size Tokens extracted")
    pack_count: Optional[str] = Field(default=None, description="Extracted pack quantity")
    pressure_guess: Optional[str] = Field(default=None, description="Extracted pressure rating guess")


# Comprehensive Industrial Fitting Types
FITTING_TYPES = [
    "Street Elbow", "Reducing Tee", "90-Degree Elbow", "45-Degree Elbow",
    "Elbow", "Tee", "Coupling", "Reducing Coupling", "Nipple", "Hex Nipple", "Close Nipple",
    "Adapter", "Male Adapter", "Female Adapter", "Bushing", "Hex Bushing",
    "Union", "Cap", "Plug", "Hex Plug", "Cross", "Reducer",
    "Flange", "Valve", "Ball Valve", "Gate Valve", "Check Valve", "Fitting"
]

MATERIALS = [
    "Wrot Copper", "Copper", "Cast Bronze", "Bronze", "Lead-Free Brass", "Yellow Brass", "Red Brass", "Brass",
    "316 Stainless Steel", "304 Stainless Steel", "Stainless Steel",
    "Carbon Steel", "Forged Steel", "Malleable Iron", "Black Malleable Iron", "Galvanized Malleable Iron",
    "Ductile Iron", "Cast Iron",
    "PVC", "CPVC", "PEX", "Polypropylene", "Aluminum", "Steel"
]

CONNECTION_TYPES = [
    "FNPT x MNPT", "FNPT x FNPT", "MNPT x MNPT", "FNPT", "MNPT", "NPT",
    "Socket Weld", "Butt Weld", "Threaded", "Solder", "Sweat", "C x C", "C x F", "C x M",
    "Flanged", "Grooved", "Compression", "Push-to-Connect", "ProPress"
]


def parse_product_description_heuristic(part_desc: Optional[str], mfg_part_num: Optional[str] = None) -> ParsedHints:
    """
    Fast deterministic heuristic parser for Stage 2 Product Parsing.
    """
    if not part_desc:
        return ParsedHints(mpn=mfg_part_num)

    desc = part_desc.strip()

    # 1. Product Type extraction (prioritize multi-word types)
    product_type_guess = None
    sorted_types = sorted(FITTING_TYPES, key=lambda x: len(x), reverse=True)
    for ftype in sorted_types:
        if re.search(r"\b" + re.escape(ftype) + r"\b", desc, flags=re.IGNORECASE):
            product_type_guess = ftype
            break

    # 2. Material extraction (prioritize multi-word materials)
    material_guess = None
    sorted_mats = sorted(MATERIALS, key=lambda x: len(x), reverse=True)
    for mat in sorted_mats:
        if re.search(r"\b" + re.escape(mat) + r"\b", desc, flags=re.IGNORECASE):
            material_guess = mat
            break

    # 3. Connection type extraction
    connection_guess = None
    sorted_conns = sorted(CONNECTION_TYPES, key=lambda x: len(x), reverse=True)
    for conn in sorted_conns:
        if re.search(r"\b" + re.escape(conn) + r"\b", desc, flags=re.IGNORECASE):
            connection_guess = conn
            break

    # 4. Dimension / Size extraction (e.g. 1/2", 1/2 in, 1-1/2 in, 0.75 in, 12"x1")
    dimensions_raw = []
    dim_matches = re.findall(
        r"\b\d+(?:-\d+/\d+|\s+\d+/\d+|/\d+)?(?:\.\d+)?\s*(?:\"|in|inch|inches|#|psi|lb|lbs|mm)?\b",
        desc,
        flags=re.IGNORECASE
    )
    for match in dim_matches:
        m_str = match.strip()
        if m_str and len(m_str) > 1 and not m_str.isdigit():
            dimensions_raw.append(m_str)

    # 5. Pack count extraction
    pack_count = None
    pack_match = re.search(r"\b(?:pack of|box of|pk of)\s*(\d+)\b|\b(\d+)\s*(?:/box|/pk|pack|pcs|count|ct|pc)\b", desc, flags=re.IGNORECASE)
    if pack_match:
        pack_count = pack_match.group(1) or pack_match.group(2)

    # 6. Pressure Rating guess
    pressure_guess = None
    press_match = re.search(r"\b(?:class\s*)?(\d+)\s*(?:#|lb|lbs|psi)\b", desc, flags=re.IGNORECASE)
    if press_match:
        pressure_guess = press_match.group(0)

    # 7. MPN fallback
    mpn = mfg_part_num
    if not mpn:
        mpn_match = re.search(r"\b[A-Z0-9]{4,15}(?:-[A-Z0-9]+)?\b", desc)
        if mpn_match:
            mpn = mpn_match.group(0)

    return ParsedHints(
        mpn=mpn,
        brand_guess=None,
        product_type_guess=product_type_guess,
        material_guess=material_guess,
        connection_type_guess=connection_guess,
        dimensions_raw=dimensions_raw,
        pack_count=pack_count,
        pressure_guess=pressure_guess,
    )


def parse_product_description(part_desc: Optional[str], mfg_part_num: Optional[str] = None) -> ParsedHints:
    """
    Stage 2 — Product Parser.
    Deterministic heuristic engine first.
    Invokes LLM hypothesis generation ONLY when heuristic parsing is ambiguous / empty.
    """
    heuristic_hints = parse_product_description_heuristic(part_desc, mfg_part_num=mfg_part_num)

    # If heuristic parsed product type or material or dimensions, return directly (fast, deterministic)
    if heuristic_hints.product_type_guess or heuristic_hints.material_guess or heuristic_hints.dimensions_raw:
        return heuristic_hints

    # LLM fallback for cryptic descriptions
    gemini_key = os.environ.get("GEMINI_API_KEY")
    if gemini_key and part_desc:
        try:
            from google import genai
            from google.genai import types
            client = genai.Client(api_key=gemini_key)
            prompt = f"Parse the following product description into structured JSON hints:\nPart Number: {mfg_part_num or ''}\nDescription: {part_desc}\n\nRespond strictly with JSON: {{ 'mpn': str, 'brand_guess': str, 'product_type_guess': str, 'material_guess': str, 'connection_type_guess': str, 'dimensions_raw': list[str], 'pack_count': str, 'pressure_guess': str }}"

            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.0,
                )
            )
            data = json.loads(response.text)
            return ParsedHints(
                mpn=data.get("mpn") or mfg_part_num,
                brand_guess=data.get("brand_guess"),
                product_type_guess=data.get("product_type_guess") or heuristic_hints.product_type_guess,
                material_guess=data.get("material_guess") or heuristic_hints.material_guess,
                connection_type_guess=data.get("connection_type_guess") or heuristic_hints.connection_type_guess,
                dimensions_raw=data.get("dimensions_raw") or heuristic_hints.dimensions_raw,
                pack_count=data.get("pack_count") or heuristic_hints.pack_count,
                pressure_guess=data.get("pressure_guess") or heuristic_hints.pressure_guess,
            )
        except Exception:
            pass

    return heuristic_hints
