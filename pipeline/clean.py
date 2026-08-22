import re
from typing import Dict, Any, Optional, List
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

# Canonical Aliases for Universal Schema Recognition
MPN_ALIASES = [
    "Mfg_Part_Num", "Part Number", "Part_Number", "Part_No", "PartNo", "MPN",
    "Item Number", "Item_Number", "Item_Code", "ItemCode", "SKU", "Catalog Number",
    "Catalog_Number", "PartNum", "mfg_part_num", "part_number", "item_number", "sku"
]

DESC_ALIASES = [
    "Part_Desc", "Part Description", "Description", "Product Description",
    "Product_Description", "Item Description", "Item_Description", "Title",
    "Product_Title", "PartDesc", "part_desc", "description", "product_description"
]

MANUF_ALIASES = [
    "Part_Manuf", "Part Manufacturer", "Manufacturer", "Manufacturer Name",
    "Manufacturer_Name", "Maker", "Vendor", "Mfr", "Manuf", "Mfg_Name", "Mfg",
    "part_manuf", "manufacturer", "vendor", "mfr"
]

BRAND_ALIASES = [
    "DIB_Brand", "E1_Brand", "Unilog_Brand", "Brand", "Brand Name", "Brand_Name",
    "Trademark", "brand", "brand_name", "dib_brand"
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
    if not text or text.lower() == "nan":
        return None

    # Replace tabs, newlines, multiple spaces with single space
    text = re.sub(r"[\s\t\r\n]+", " ", text).strip()

    # Check against known placeholder patterns (case-insensitive)
    for pattern in PLACEHOLDER_PATTERNS:
        if re.match(pattern, text, flags=re.IGNORECASE):
            return None

    return text


def find_field_by_aliases(row: Dict[str, Any], aliases: List[str]) -> Optional[Any]:
    """
    Helper to look up a field in a dictionary using a prioritized list of aliases (case-insensitive fallback).
    """
    # 1. Exact match
    for alias in aliases:
        if alias in row and row[alias] is not None:
            return row[alias]

    # 2. Case-insensitive key match
    lower_map = {k.lower().strip(): v for k, v in row.items()}
    for alias in aliases:
        lower_alias = alias.lower().strip()
        if lower_alias in lower_map and lower_map[lower_alias] is not None:
            return lower_map[lower_alias]

    return None


def clean_input_row(row: Dict[str, Any], custom_mapping: Optional[Dict[str, str]] = None) -> CleanedRow:
    """
    Stage 1 — Input Cleaner (Data-Source Agnostic).
    Transforms any raw CSV/XLSX row dict into structured CleanedRow using universal schema matching or custom column mapping.
    Preserves original raw_row for full traceability.
    """
    if custom_mapping:
        mpn_key = custom_mapping.get("mpn")
        desc_key = custom_mapping.get("description")
        mfr_key = custom_mapping.get("manufacturer")
        brand_key = custom_mapping.get("brand")

        mpn = clean_text_field(row.get(mpn_key)) if mpn_key else None
        part_desc = clean_text_field(row.get(desc_key)) if desc_key else None
        part_manuf = clean_text_field(row.get(mfr_key)) if mfr_key else None
        dib_brand = clean_text_field(row.get(brand_key)) if brand_key else None
        e1_brand = None
        unilog_brand = None
    else:
        mpn = clean_text_field(find_field_by_aliases(row, MPN_ALIASES))
        part_desc = clean_text_field(find_field_by_aliases(row, DESC_ALIASES))
        part_manuf = clean_text_field(find_field_by_aliases(row, MANUF_ALIASES))

        # Check explicit brands first
        e1_brand = clean_text_field(row.get("E1_Brand"))
        unilog_brand = clean_text_field(row.get("Unilog_Brand"))
        dib_brand = clean_text_field(row.get("DIB_Brand"))
        if not (e1_brand or unilog_brand or dib_brand):
            dib_brand = clean_text_field(find_field_by_aliases(row, BRAND_ALIASES))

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
