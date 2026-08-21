import re
from typing import Optional, Dict, Any, List, Tuple
from pydantic import BaseModel, Field
from rapidfuzz import fuzz, process


class EntityMatchResult(BaseModel):
    manufacturer_name: Optional[str] = Field(default=None, description="Resolved canonical manufacturer name")
    manufacturer_code: Optional[str] = Field(default=None, description="Resolved manufacturer code")
    brand_name: Optional[str] = Field(default=None, description="Resolved canonical brand name")
    brand_code: Optional[str] = Field(default=None, description="Resolved brand code")
    mfr_match_method: str = Field(default="unmatched", description="Method used to resolve manufacturer")
    mfr_match_score: float = Field(default=0.0, description="Manufacturer match score (0-100)")
    brand_match_method: str = Field(default="unmatched", description="Method used to resolve brand")
    brand_match_score: float = Field(default=0.0, description="Brand match score (0-100)")


# Legal and corporate suffixes to strip during normalization
LEGAL_SUFFIXES_REGEX = r"\b(inc|incorporated|llc|ltd|limited|corp|corporation|co|company|group|n\.v\.|s\.a\.|gmbh)\b"
TRADEMARK_SYMBOLS_REGEX = r"[®™©]"


def normalize_entity_string(text: str) -> str:
    """
    Normalizes string for robust entity matching:
    1. Lowercase.
    2. Strip trademark symbols (®, ™, etc.).
    3. Remove legal suffixes (Inc, LLC, Corp, etc.).
    4. Strip non-alphanumeric characters.
    5. Collapse whitespace.
    """
    if not text:
        return ""

    s = text.lower()
    s = re.sub(TRADEMARK_SYMBOLS_REGEX, "", s)
    s = re.sub(LEGAL_SUFFIXES_REGEX, "", s)
    s = re.sub(r"[^\w\s]", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def extract_code_from_parentheses(text: str) -> Tuple[Optional[str], Optional[str]]:
    """
    Extracts name and code if string matches 'Name (CODE)' pattern.
    Example: 'Freud Inc (2435)' -> ('Freud Inc', '2435')
    """
    if not text:
        return None, None

    match = re.search(r"^(.*?)\s*\(([^)]+)\)$", text.strip())
    if match:
        name_part = match.group(1).strip()
        code_part = match.group(2).strip()
        return name_part, code_part
    return text.strip(), None


class EntityResolutionEngine:
    def __init__(self, master_mfrs: Optional[List[Dict[str, str]]] = None, master_brands: Optional[List[Dict[str, str]]] = None):
        """
        master_mfrs: list of dicts with keys 'name', 'code'
        master_brands: list of dicts with keys 'name', 'code'
        """
        self.master_mfrs = master_mfrs or []
        self.master_brands = master_brands or []

        # Maps for quick lookup
        self.mfr_exact_map = {m["name"].strip().lower(): m for m in self.master_mfrs if "name" in m}
        self.brand_exact_map = {b["name"].strip().lower(): b for b in self.master_brands if "name" in b}

        self.mfr_norm_map = {normalize_entity_string(m["name"]): m for m in self.master_mfrs if "name" in m}
        self.brand_norm_map = {normalize_entity_string(b["name"]): b for b in self.master_brands if "name" in b}

    def resolve_manufacturer(self, raw_mfr: Optional[str]) -> Tuple[Optional[str], Optional[str], str, float]:
        if not raw_mfr:
            return None, None, "none", 0.0

        # Step 1: Extract embedded code pattern e.g. "Freud Inc (2435)"
        name_part, code_part = extract_code_from_parentheses(raw_mfr)
        target_name = name_part or raw_mfr

        # Step 2: Exact match against master directory
        lower_target = target_name.strip().lower()
        if lower_target in self.mfr_exact_map:
            matched = self.mfr_exact_map[lower_target]
            return matched["name"], matched.get("code") or code_part, "exact", 100.0

        # Step 3: Normalized string match
        norm_target = normalize_entity_string(target_name)
        if norm_target and norm_target in self.mfr_norm_map:
            matched = self.mfr_norm_map[norm_target]
            return matched["name"], matched.get("code") or code_part, "normalized", 95.0

        # Step 4: RapidFuzz token sort ratio against master list if available
        if self.master_mfrs:
            master_names = [m["name"] for m in self.master_mfrs]
            match_res = process.extractOne(target_name, master_names, scorer=fuzz.token_sort_ratio)
            if match_res and match_res[1] >= 85:
                best_name, score, idx = match_res[0], match_res[1], match_res[2]
                matched = self.master_mfrs[idx]
                return matched["name"], matched.get("code") or code_part, "fuzzy", float(score)

        # Fallback: strip legal suffixes but preserve original casing
        # Don't call .title() — it would turn "NIBCO" into "Nibco"
        clean_name = re.sub(LEGAL_SUFFIXES_REGEX, "", target_name, flags=re.IGNORECASE).strip()
        clean_name = re.sub(r"\s+", " ", clean_name).strip()
        # Only apply title-case if the name is all-lowercase (indicates messy source data)
        if clean_name == clean_name.lower():
            clean_name = clean_name.title()
        return clean_name, code_part, "heuristic_cleaned", 75.0 if code_part else 60.0

    def resolve_brand(self, raw_brand: Optional[str], resolved_mfr_name: Optional[str] = None) -> Tuple[Optional[str], Optional[str], str, float]:
        if not raw_brand:
            if resolved_mfr_name:
                # Default brand to resolved manufacturer if brand is missing
                return resolved_mfr_name, None, "mfr_fallback", 50.0
            return None, None, "none", 0.0

        # Step 1: Exact match
        lower_target = raw_brand.strip().lower()
        if lower_target in self.brand_exact_map:
            matched = self.brand_exact_map[lower_target]
            return matched["name"], matched.get("code"), "exact", 100.0

        # Step 2: Normalized match
        norm_target = normalize_entity_string(raw_brand)
        if norm_target and norm_target in self.brand_norm_map:
            matched = self.brand_norm_map[norm_target]
            return matched["name"], matched.get("code"), "normalized", 95.0

        # Step 3: RapidFuzz matching if master brands exist
        if self.master_brands:
            master_names = [b["name"] for b in self.master_brands]
            match_res = process.extractOne(raw_brand, master_names, scorer=fuzz.token_sort_ratio)
            if match_res and match_res[1] >= 85:
                best_name, score, idx = match_res[0], match_res[1], match_res[2]
                matched = self.master_brands[idx]
                return matched["name"], matched.get("code"), "fuzzy", float(score)

        # Fallback: strip trademark symbols, preserve original casing
        clean_brand = re.sub(TRADEMARK_SYMBOLS_REGEX, "", raw_brand).strip()
        clean_brand = re.sub(r"\s+", " ", clean_brand).strip()
        if clean_brand == clean_brand.lower():
            clean_brand = clean_brand.title()
        return clean_brand, None, "heuristic_cleaned", 70.0

    def resolve_entities(self, raw_mfr: Optional[str], raw_brand: Optional[str]) -> EntityMatchResult:
        mfr_name, mfr_code, mfr_method, mfr_score = self.resolve_manufacturer(raw_mfr)
        brand_name, brand_code, brand_method, brand_score = self.resolve_brand(raw_brand, resolved_mfr_name=mfr_name)

        return EntityMatchResult(
            manufacturer_name=mfr_name,
            manufacturer_code=mfr_code,
            brand_name=brand_name,
            brand_code=brand_code,
            mfr_match_method=mfr_method,
            mfr_match_score=mfr_score,
            brand_match_method=brand_method,
            brand_match_score=brand_score,
        )
