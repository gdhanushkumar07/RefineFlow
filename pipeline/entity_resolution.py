import os
import json
import re
from typing import Optional, Dict, Any, List, Tuple
from pydantic import BaseModel, Field
from rapidfuzz import fuzz, process


class ResolvedEntity(BaseModel):
    input_value: Optional[str] = Field(default=None, description="Raw input string")
    canonical_value: Optional[str] = Field(default=None, description="Resolved canonical name")
    code: Optional[str] = Field(default=None, description="Resolved code/identifier")
    match_method: str = Field(default="none", description="Method: exact|normalized|fuzzy|semantic|llm|heuristic_cleaned|none")
    confidence: float = Field(default=0.0, description="Confidence score between 0.0 and 1.0")
    human_review_required: bool = Field(default=False, description="Flag indicating human review is needed")


class EntityMatchResult(BaseModel):
    manufacturer_name: Optional[str] = Field(default=None, description="Resolved canonical manufacturer name")
    manufacturer_code: Optional[str] = Field(default=None, description="Resolved manufacturer code")
    brand_name: Optional[str] = Field(default=None, description="Resolved canonical brand name")
    brand_code: Optional[str] = Field(default=None, description="Resolved brand code")
    mfr_match_method: str = Field(default="unmatched", description="Method used to resolve manufacturer")
    mfr_match_score: float = Field(default=0.0, description="Manufacturer match score (0-100)")
    brand_match_method: str = Field(default="unmatched", description="Method used to resolve brand")
    brand_match_score: float = Field(default=0.0, description="Brand match score (0-100)")
    manufacturer: Optional[ResolvedEntity] = Field(default=None, description="Explainable manufacturer entity")
    brand: Optional[ResolvedEntity] = Field(default=None, description="Explainable brand entity")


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
    def __init__(self, master_mfrs: Optional[List[Dict[str, Any]]] = None, master_brands: Optional[List[Dict[str, Any]]] = None):
        """
        Loads master manufacturer and brand data from reference directory if not explicitly provided.
        """
        ref_dir = os.path.join(os.path.dirname(__file__), "../data/reference")

        if master_mfrs is None:
            mfr_path = os.path.join(ref_dir, "manufacturers_master.json")
            if os.path.exists(mfr_path):
                with open(mfr_path, "r", encoding="utf-8") as f:
                    master_mfrs = json.load(f)
            else:
                master_mfrs = []

        if master_brands is None:
            brand_path = os.path.join(ref_dir, "brands_master.json")
            if os.path.exists(brand_path):
                with open(brand_path, "r", encoding="utf-8") as f:
                    master_brands = json.load(f)
            else:
                master_brands = []

        self.master_mfrs = master_mfrs or []
        self.master_brands = master_brands or []

        # Maps for quick exact lookup
        self.mfr_exact_map: Dict[str, Dict[str, Any]] = {}
        self.mfr_norm_map: Dict[str, Dict[str, Any]] = {}

        for m in self.master_mfrs:
            name = m.get("canonical_name") or m.get("name") or ""
            if name:
                self.mfr_exact_map[name.strip().lower()] = m
                norm_name = normalize_entity_string(name)
                if norm_name:
                    self.mfr_norm_map[norm_name] = m

            # Index aliases
            for alias in m.get("aliases", []):
                self.mfr_exact_map[alias.strip().lower()] = m
                norm_al = normalize_entity_string(alias)
                if norm_al:
                    self.mfr_norm_map[norm_al] = m

        self.brand_exact_map: Dict[str, Dict[str, Any]] = {}
        self.brand_norm_map: Dict[str, Dict[str, Any]] = {}

        for b in self.master_brands:
            b_name = b.get("canonical_name") or b.get("name") or ""
            if b_name:
                self.brand_exact_map[b_name.strip().lower()] = b
                norm_b = normalize_entity_string(b_name)
                if norm_b:
                    self.brand_norm_map[norm_b] = b

            for alias in b.get("aliases", []):
                self.brand_exact_map[alias.strip().lower()] = b
                norm_al = normalize_entity_string(alias)
                if norm_al:
                    self.brand_norm_map[norm_al] = b

    def resolve_manufacturer(self, raw_mfr: Optional[str]) -> ResolvedEntity:
        """
        Executes 5-tier manufacturer resolution hierarchy:
        1. Exact match vs Master Directory
        2. Normalized exact match (casefold, legal suffix stripping)
        3. Fuzzy match (RapidFuzz token_sort_ratio >= 85)
        4. Heuristic / embedded code extraction
        5. Flag HUMAN_REVIEW_REQUIRED when confidence < 0.60
        """
        if not raw_mfr or str(raw_mfr).strip() in ["-", "--", "None", "null"]:
            return ResolvedEntity(
                input_value=raw_mfr,
                canonical_value=None,
                code=None,
                match_method="none",
                confidence=0.0,
                human_review_required=True
            )

        raw_str = str(raw_mfr).strip()
        name_part, code_part = extract_code_from_parentheses(raw_str)
        target_name = name_part or raw_str

        # 1. Exact match against master directory
        lower_target = target_name.strip().lower()
        if lower_target in self.mfr_exact_map:
            matched = self.mfr_exact_map[lower_target]
            c_name = matched.get("canonical_name") or matched.get("name")
            c_code = matched.get("code") or code_part
            return ResolvedEntity(
                input_value=raw_str,
                canonical_value=c_name,
                code=c_code,
                match_method="exact",
                confidence=1.0,
                human_review_required=False
            )

        # 2. Normalized string match
        norm_target = normalize_entity_string(target_name)
        if norm_target and norm_target in self.mfr_norm_map:
            matched = self.mfr_norm_map[norm_target]
            c_name = matched.get("canonical_name") or matched.get("name")
            c_code = matched.get("code") or code_part
            return ResolvedEntity(
                input_value=raw_str,
                canonical_value=c_name,
                code=c_code,
                match_method="normalized",
                confidence=0.95,
                human_review_required=False
            )

        # 3. Fuzzy match using RapidFuzz
        if self.master_mfrs:
            master_names = [m.get("canonical_name") or m.get("name") for m in self.master_mfrs if m.get("canonical_name") or m.get("name")]
            match_res = process.extractOne(target_name, master_names, scorer=fuzz.token_sort_ratio)
            if match_res and match_res[1] >= 85:
                best_name, score, idx = match_res[0], match_res[1], match_res[2]
                matched = self.master_mfrs[idx]
                c_name = matched.get("canonical_name") or matched.get("name") or best_name
                c_code = matched.get("code") or code_part
                conf = round(float(score) / 100.0, 2)
                return ResolvedEntity(
                    input_value=raw_str,
                    canonical_value=c_name,
                    code=c_code,
                    match_method="fuzzy",
                    confidence=conf,
                    human_review_required=(conf < 0.80)
                )

        # 4. Fallback: Clean legal suffixes and titlecase
        clean_name = re.sub(LEGAL_SUFFIXES_REGEX, "", target_name, flags=re.IGNORECASE).strip()
        clean_name = re.sub(r"\s+", " ", clean_name).title()
        conf = 0.75 if code_part else 0.55
        return ResolvedEntity(
            input_value=raw_str,
            canonical_value=clean_name,
            code=code_part,
            match_method="heuristic_cleaned",
            confidence=conf,
            human_review_required=(conf < 0.60)
        )

    def resolve_brand(self, raw_brand: Optional[str], resolved_mfr: Optional[ResolvedEntity] = None) -> ResolvedEntity:
        """
        Executes 5-tier brand resolution hierarchy:
        1. Exact match vs Brand Master
        2. Normalized match
        3. Fuzzy match (RapidFuzz)
        4. Manufacturer correlation fallback
        5. Flag HUMAN_REVIEW_REQUIRED when confidence < 0.60
        """
        if not raw_brand or str(raw_brand).strip() in ["-", "--", "None", "null", "-- Unbranded --", "-- No Unilog Brand --", "-- No DIB Brand --"]:
            if resolved_mfr and resolved_mfr.canonical_value:
                # Default brand to manufacturer name
                return ResolvedEntity(
                    input_value=raw_brand,
                    canonical_value=resolved_mfr.canonical_value,
                    code=resolved_mfr.code,
                    match_method="mfr_fallback",
                    confidence=0.60,
                    human_review_required=False
                )
            return ResolvedEntity(
                input_value=raw_brand,
                canonical_value=None,
                code=None,
                match_method="none",
                confidence=0.0,
                human_review_required=True
            )

        raw_str = str(raw_brand).strip()

        # 1. Exact match
        lower_target = raw_str.lower()
        if lower_target in self.brand_exact_map:
            matched = self.brand_exact_map[lower_target]
            c_name = matched.get("canonical_name") or matched.get("name")
            c_code = matched.get("code")
            return ResolvedEntity(
                input_value=raw_str,
                canonical_value=c_name,
                code=c_code,
                match_method="exact",
                confidence=1.0,
                human_review_required=False
            )

        # 2. Normalized match
        norm_target = normalize_entity_string(raw_str)
        if norm_target and norm_target in self.brand_norm_map:
            matched = self.brand_norm_map[norm_target]
            c_name = matched.get("canonical_name") or matched.get("name")
            c_code = matched.get("code")
            return ResolvedEntity(
                input_value=raw_str,
                canonical_value=c_name,
                code=c_code,
                match_method="normalized",
                confidence=0.95,
                human_review_required=False
            )

        # 3. Fuzzy match
        if self.master_brands:
            master_names = [b.get("canonical_name") or b.get("name") for b in self.master_brands if b.get("canonical_name") or b.get("name")]
            match_res = process.extractOne(raw_str, master_names, scorer=fuzz.token_sort_ratio)
            if match_res and match_res[1] >= 85:
                best_name, score, idx = match_res[0], match_res[1], match_res[2]
                matched = self.master_brands[idx]
                c_name = matched.get("canonical_name") or matched.get("name") or best_name
                c_code = matched.get("code")
                conf = round(float(score) / 100.0, 2)
                return ResolvedEntity(
                    input_value=raw_str,
                    canonical_value=c_name,
                    code=c_code,
                    match_method="fuzzy",
                    confidence=conf,
                    human_review_required=(conf < 0.80)
                )

        # 4. Fallback: Clean trademark symbols and titlecase
        clean_brand = re.sub(TRADEMARK_SYMBOLS_REGEX, "", raw_str).strip()
        clean_brand = re.sub(r"\s+", " ", clean_brand).title()
        return ResolvedEntity(
            input_value=raw_str,
            canonical_value=clean_brand,
            code=None,
            match_method="heuristic_cleaned",
            confidence=0.70,
            human_review_required=False
        )

    def resolve_entities(self, raw_mfr: Optional[str], raw_brand: Optional[str]) -> EntityMatchResult:
        mfr_entity = self.resolve_manufacturer(raw_mfr)
        brand_entity = self.resolve_brand(raw_brand, resolved_mfr=mfr_entity)

        return EntityMatchResult(
            manufacturer_name=mfr_entity.canonical_value,
            manufacturer_code=mfr_entity.code,
            brand_name=brand_entity.canonical_value,
            brand_code=brand_entity.code,
            mfr_match_method=mfr_entity.match_method,
            mfr_match_score=round(mfr_entity.confidence * 100.0, 1),
            brand_match_method=brand_entity.match_method,
            brand_match_score=round(brand_entity.confidence * 100.0, 1),
            manufacturer=mfr_entity,
            brand=brand_entity,
        )
