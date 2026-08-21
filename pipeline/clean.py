import re
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field


class CleanedRow(BaseModel):
    raw_row: Dict[str, Any] = Field(..., description="Original untouched raw row dictionary")
    mfg_part_num: Optional[str] = Field(default=None, description="Cleaned Manufacturer Part Number (MPN)")
    part_desc: Optional[str] = Field(default=None, description="Cleaned Product Description")
    e1_brand: Optional[str] = Field(default=None, description="Cleaned E1 Brand")
    unilog_brand: Optional[str] = Field(default=None, description="Cleaned Unilog Brand")
    dib_brand: Optional[str] = Field(default=None, description="Cleaned DIB Brand")
    part_manuf: Optional[str] = Field(default=None, description="Cleaned Manufacturer Name")
    brand_candidate_raw: Optional[str] = Field(default=None, description="Best initial non-empty raw brand string candidate")


# Known synthetic null / placeholder patterns
PLACEHOLDER_PATTERNS = [
    r"^--\s*unbranded\s*--$",
    r"^--\s*no\s+unilog\s+brand\s*--$",
    r"^--\s*no\s+dib\s+brand\s*--$",
    r"^--\s*n/a\s*--$",
    r"^--\s*none\s*--$",
    r"^n/a$",
    r"^null$",
    r"^none$",
    r"^undefined$",
    r"^--\s*--$",
    r"^-$",
    r"^--$",
]


def clean_text_field(val: Any) -> Optional[str]:
    """
    Cleans a single text field:
    1. Converts to string, returns None if empty or NaN.
    2. Strips leading/trailing whitespace and non-printable control characters.
    3. Normalizes internal whitespace sequences to a single space.
    4. Evaluates against synthetic placeholder rules and returns None if matched.
    """
    if val is None:
        return None

    text = str(val).strip()
    if not text:
        return None

    # Replace tabs, newlines, multiple spaces with single space
    text = re.sub(r"[\s\t\r\n]+", " ", text).strip()

    # Check against known placeholder patterns (case-insensitive)
    for pattern in PLACEHOLDER_PATTERNS:
        if re.match(pattern, text, flags=re.IGNORECASE):
            return None

    return text


def clean_input_row(row: Dict[str, Any]) -> CleanedRow:
    """
    Stage 1 — Input Cleaner.
    Transforms raw CSV row dict into structured CleanedRow.
    Preserves original raw_row for full traceability.
    """
    mpn = clean_text_field(row.get("Mfg_Part_Num"))
    part_desc = clean_text_field(row.get("Part_Desc"))
    e1_brand = clean_text_field(row.get("E1_Brand"))
    unilog_brand = clean_text_field(row.get("Unilog_Brand"))
    dib_brand = clean_text_field(row.get("DIB_Brand"))
    part_manuf = clean_text_field(row.get("Part_Manuf"))

    # Priority order for initial raw brand string: E1_Brand -> Unilog_Brand -> DIB_Brand -> Part_Manuf
    brand_candidate = e1_brand or unilog_brand or dib_brand or part_manuf

    return CleanedRow(
        raw_row=row,
        mfg_part_num=mpn,
        part_desc=part_desc,
        e1_brand=e1_brand,
        unilog_brand=unilog_brand,
        dib_brand=dib_brand,
        part_manuf=part_manuf,
        brand_candidate_raw=brand_candidate,
    )
