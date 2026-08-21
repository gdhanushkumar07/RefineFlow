import os
import json
import re
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from dotenv import load_dotenv

from pipeline.logger import get_logger

# Load environment variables from .env file if present
load_dotenv()

logger = get_logger(__name__)


class ParsedHints(BaseModel):
    mpn: Optional[str] = Field(default=None, description="Extracted Manufacturer Part Number (MPN)")
    brand_guess: Optional[str] = Field(default=None, description="Parsed Brand Token")
    product_type_guess: Optional[str] = Field(default=None, description="Parsed Product/Fitting Type Token")
    material_guess: Optional[str] = Field(default=None, description="Parsed Material Token")
    connection_type_guess: Optional[str] = Field(default=None, description="Parsed Connection Type Token")
    dimensions_raw: List[str] = Field(default_factory=list, description="Raw Dimension/Size Tokens extracted")
    pack_count: Optional[str] = Field(default=None, description="Extracted pack quantity")
    pressure_guess: Optional[str] = Field(default=None, description="Extracted pressure rating guess")


# Industrial Fitting Types Dictionary
FITTING_TYPES = [
    "Street Elbow", "Reducing Tee", "Elbow", "Tee", "Coupling", "Nipple",
    "Adapter", "Bushing", "Union", "Cap", "Plug", "Cross", "Reducer",
    "Flange", "Valve", "Fitting"
]

MATERIALS = [
    "Stainless Steel", "Carbon Steel", "Malleable Iron", "Ductile Iron",
    "Cast Iron", "Brass", "Bronze", "Copper", "PVC", "CPVC", "PEX",
    "Polypropylene", "Aluminum", "Steel"
]

CONNECTION_TYPES = [
    "FNPT x MNPT", "FNPT x FNPT", "MNPT x MNPT", "FNPT", "MNPT", "NPT",
    "Socket Weld", "Butt Weld", "Threaded", "Solder", "Sweat", "C x C",
    "Flanged", "Grooved", "Compression", "Push-to-Connect"
]


def parse_product_description_heuristic(part_desc: Optional[str], mfg_part_num: Optional[str] = None) -> ParsedHints:
    """
    Fast deterministic heuristic parser for Stage 2 Product Parsing.
    """
    if not part_desc:
        return ParsedHints(mpn=mfg_part_num)

    desc = part_desc.strip()

    # 1. Product Type extraction
    product_type_guess = None
    for ftype in FITTING_TYPES:
        if re.search(r"\b" + re.escape(ftype) + r"\b", desc, flags=re.IGNORECASE):
            product_type_guess = ftype
            break

    # 2. Material extraction
    material_guess = None
    for mat in MATERIALS:
        if re.search(r"\b" + re.escape(mat) + r"\b", desc, flags=re.IGNORECASE):
            material_guess = mat
            break

    # 3. Connection type extraction
    connection_guess = None
    for conn in CONNECTION_TYPES:
        if re.search(r"\b" + re.escape(conn) + r"\b", desc, flags=re.IGNORECASE):
            connection_guess = conn
            break

    # 4. Dimension / Size extraction
    dimensions_raw = []
    dim_matches = re.findall(r"\b\d+(?:/\d+)?(?:\.\d+)?\s*(?:\"|in|inch|inches|#|psi|lb|lbs)?\b", desc, flags=re.IGNORECASE)
    for match in dim_matches:
        m_str = match.strip()
        if m_str and len(m_str) > 1 and not m_str.isdigit():
            dimensions_raw.append(m_str)

    # 5. Pack count extraction
    pack_count = None
    pack_match = re.search(r"\b(?:pack of|box of|pk of)\s*(\d+)\b|\b(\d+)\s*(?:/box|/pk|pack|pcs|count|ct)\b", desc, flags=re.IGNORECASE)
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
    Primary LLM: Google Gemini API (GEMINI_API_KEY).
    Secondary LLM: OpenAI API (OPENAI_API_KEY).
    Fallback: Deterministic Heuristic Engine.
    """
    gemini_key = os.environ.get("GEMINI_API_KEY")
    if gemini_key and part_desc:
        try:
            from google import genai
            client = genai.Client(api_key=gemini_key)
            prompt = f"Parse the following product description into structured JSON hints:\nPart Number: {mfg_part_num or ''}\nDescription: {part_desc}\n\nRespond strictly with JSON schema: {{ 'mpn': str, 'brand_guess': str, 'product_type_guess': str, 'material_guess': str, 'connection_type_guess': str, 'dimensions_raw': list[str], 'pack_count': str, 'pressure_guess': str }}"

            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
                config={"response_mime_type": "application/json"}
            )
            data = json.loads(response.text)
            return ParsedHints(
                mpn=data.get("mpn") or mfg_part_num,
                brand_guess=data.get("brand_guess"),
                product_type_guess=data.get("product_type_guess"),
                material_guess=data.get("material_guess"),
                connection_type_guess=data.get("connection_type_guess"),
                dimensions_raw=data.get("dimensions_raw") or [],
                pack_count=data.get("pack_count"),
                pressure_guess=data.get("pressure_guess"),
            )
        except Exception as e:
            logger.warning(f"Gemini API call failed for desc='{(part_desc or '')[:60]}...': {e}. Falling back to OpenAI.")

    # Secondary LLM fallback: OpenAI API
    openai_key = os.environ.get("OPENAI_API_KEY")
    if openai_key and part_desc:
        try:
            import openai
            client = openai.OpenAI(api_key=openai_key)
            prompt = f"Parse the following product description into structured JSON hints:\nPart Number: {mfg_part_num or ''}\nDescription: {part_desc}\n\nRespond strictly with JSON schema: {{ 'mpn': str, 'brand_guess': str, 'product_type_guess': str, 'material_guess': str, 'connection_type_guess': str, 'dimensions_raw': list[str], 'pack_count': str, 'pressure_guess': str }}"

            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.0,
                response_format={"type": "json_object"}
            )
            data = json.loads(response.choices[0].message.content)
            return ParsedHints(
                mpn=data.get("mpn") or mfg_part_num,
                brand_guess=data.get("brand_guess"),
                product_type_guess=data.get("product_type_guess"),
                material_guess=data.get("material_guess"),
                connection_type_guess=data.get("connection_type_guess"),
                dimensions_raw=data.get("dimensions_raw") or [],
                pack_count=data.get("pack_count"),
                pressure_guess=data.get("pressure_guess"),
            )
        except Exception as e:
            logger.warning(f"OpenAI API call failed for desc='{(part_desc or '')[:60]}...': {e}. Falling back to heuristic parser.")

    return parse_product_description_heuristic(part_desc, mfg_part_num=mfg_part_num)
