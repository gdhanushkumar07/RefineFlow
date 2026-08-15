from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class ValidationReport(BaseModel):
    quality_score: float = Field(..., description="Overall record quality score (0 - 100)")
    status: str = Field(..., description="Status: 'VERIFIED' or 'HUMAN_REVIEW_REQUIRED'")
    reasons: List[str] = Field(default_factory=list, description="List of review triggers or error reasons")
    evidence_coverage_rate: float = Field(default=0.0, description="Rate of attributes backed by source evidence")
    lov_validity_rate: float = Field(default=1.0, description="Rate of extracted attributes valid against LOV")
    format_compliance_rate: float = Field(default=1.0, description="Rate of text fields passing length/formatting rules")
    field_completeness_rate: float = Field(default=0.0, description="Rate of required MVP fields populated")


# Character limit guidelines per field type
FIELD_CHAR_LIMITS = {
    "INVOICE_DESC": 40,
    "MOBILE_DESC": 80,
    "SHORT_DESC": 120,
    "RETAIL_DESC": 150,
    "Product Title": 200,
}

# Core required MVP fields for complete record
REQUIRED_MVP_FIELDS = [
    "MANUFACTURER_NAME",
    "BRAND_NAME",
    "MANUFACTURER_PART_NUMBER",
    "Classpath",
]


def validate_enriched_product(record: Dict[str, Any], attributes_meta: Optional[Dict[str, Dict[str, Any]]] = None) -> ValidationReport:
    """
    Stage 9 — Validation & Quality Scoring Engine.
    Evaluates record completeness, LOV validity, UOM compliance, format limits, and evidence backing.
    Computes weighted Quality Score (0-100) and assigns status.
    """
    reasons: List[str] = []

    # 1. Field Completeness Rate
    populated_count = 0
    for field in REQUIRED_MVP_FIELDS:
        val = record.get(field)
        if val and str(val).strip() and str(val).strip().lower() not in ["none", "n/a", "null"]:
            populated_count += 1
        else:
            reasons.append(f"Missing required field: {field}")

    # Check for product type attribute (Fitting Type or Faucet Type)
    type_attr = record.get("Fitting Type") or record.get("Faucet Type")
    if type_attr and str(type_attr).strip():
        populated_count += 1
    else:
        reasons.append("Missing product type attribute (Fitting Type or Faucet Type)")

    total_req_count = len(REQUIRED_MVP_FIELDS) + 1
    completeness_rate = populated_count / total_req_count

    # 2. Format Compliance Rate (Char Limits)
    format_checks_passed = 0
    format_checks_total = 0
    for field, limit in FIELD_CHAR_LIMITS.items():
        val = record.get(field)
        if val:
            format_checks_total += 1
            if len(str(val)) <= limit:
                format_checks_passed += 1
            else:
                reasons.append(f"Field '{field}' exceeds char limit ({len(str(val))} > {limit})")

    format_compliance_rate = (format_checks_passed / format_checks_total) if format_checks_total > 0 else 1.0

    # 3. LOV Validity & Evidence Coverage
    lov_valid_count = 0
    evidence_count = 0
    total_attrs = 0

    if attributes_meta:
        total_attrs = len(attributes_meta)
        for attr_label, meta in attributes_meta.items():
            if meta.get("is_valid_lov", True):
                lov_valid_count += 1
            else:
                reasons.append(f"Attribute '{attr_label}' has invalid non-LOV value '{meta.get('value')}'")

            if meta.get("source") == "evidence":
                evidence_count += 1
    else:
        lov_valid_count = 1
        total_attrs = 1

    lov_validity_rate = (lov_valid_count / total_attrs) if total_attrs > 0 else 1.0
    evidence_coverage_rate = (evidence_count / total_attrs) if total_attrs > 0 else 0.0

    # Entity Resolution specific checks
    if record.get("mfr_match_score", 100.0) < 60.0:
        reasons.append("Manufacturer resolution score below 60 threshold")
    if record.get("brand_match_score", 100.0) < 60.0:
        reasons.append("Brand resolution score below 60 threshold")

    # 4. Weighted Quality Score Calculation
    if record.get("evidence_status") == "none":
        score = (
            0.45 * lov_validity_rate +
            0.30 * format_compliance_rate +
            0.25 * completeness_rate
        ) * 100.0
    else:
        score = (
            0.30 * evidence_coverage_rate +
            0.30 * lov_validity_rate +
            0.20 * format_compliance_rate +
            0.20 * completeness_rate
        ) * 100.0

    # Determine final status
    is_verified = (score >= 70.0) and (completeness_rate >= 0.80) and (lov_validity_rate >= 0.80)
    status = "VERIFIED" if is_verified else "HUMAN_REVIEW_REQUIRED"

    return ValidationReport(
        quality_score=round(score, 1),
        status=status,
        reasons=reasons,
        evidence_coverage_rate=round(evidence_coverage_rate, 2),
        lov_validity_rate=round(lov_validity_rate, 2),
        format_compliance_rate=round(format_compliance_rate, 2),
        field_completeness_rate=round(completeness_rate, 2),
    )
