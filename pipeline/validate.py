from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class StructuredValidationError(BaseModel):
    field: str = Field(..., description="Name of field with validation issue")
    status: str = Field(default="FAIL", description="Status: FAIL or WARN")
    value: Optional[str] = Field(default=None, description="Current value")
    reason: str = Field(..., description="Explanation of validation failure")
    suggested_values: List[str] = Field(default_factory=list, description="Suggested valid LOV or normalized values")


class QualityScoreBreakdown(BaseModel):
    completeness: float = Field(default=0.0, description="Completeness score (0-100)")
    lov_compliance: float = Field(default=100.0, description="LOV compliance score (0-100)")
    entity_resolution: float = Field(default=100.0, description="Entity resolution confidence score (0-100)")
    evidence: float = Field(default=0.0, description="Evidence coverage score (0-100)")
    format: float = Field(default=100.0, description="Format & character limit score (0-100)")
    content_consistency: float = Field(default=100.0, description="Claim & hallucination consistency score (0-100)")


class ValidationReport(BaseModel):
    quality_score: float = Field(..., description="Overall record quality score (0 - 100)")
    status: str = Field(..., description="Status: 'VERIFIED' or 'HUMAN_REVIEW_REQUIRED'")
    reasons: List[str] = Field(default_factory=list, description="List of review triggers or error reasons")
    structured_errors: List[StructuredValidationError] = Field(default_factory=list, description="Structured validation errors")
    breakdown: QualityScoreBreakdown = Field(default_factory=QualityScoreBreakdown, description="6-factor quality score breakdown")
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


def validate_enriched_product(
    record: Dict[str, Any],
    attributes_meta: Optional[Dict[str, Dict[str, Any]]] = None,
    content_meta: Optional[Dict[str, Any]] = None
) -> ValidationReport:
    """
    Stage 9 — Comprehensive Validation & 6-Factor Quality Scoring Engine.
    Evaluates:
    1. Data completeness
    2. LOV compliance
    3. Entity resolution confidence
    4. Evidence coverage
    5. Format compliance
    6. Content consistency (Claim/Hallucination check)
    """
    reasons: List[str] = []
    structured_errors: List[StructuredValidationError] = []

    # 1. Field Completeness
    populated_count = 0
    for field in REQUIRED_MVP_FIELDS:
        val = record.get(field)
        if val and str(val).strip() and str(val).strip().lower() not in ["none", "n/a", "null", "-"]:
            populated_count += 1
        else:
            reason = f"Missing required field: {field}"
            reasons.append(reason)
            structured_errors.append(
                StructuredValidationError(field=field, status="FAIL", value=str(val), reason=reason)
            )

    type_attr = record.get("Fitting Type") or record.get("Faucet Type")
    if type_attr and str(type_attr).strip() and str(type_attr).strip().lower() not in ["none", "n/a", "null"]:
        populated_count += 1
    else:
        reason = "Missing product type attribute (Fitting Type or Faucet Type)"
        reasons.append(reason)
        structured_errors.append(
            StructuredValidationError(field="Fitting Type", status="FAIL", value=None, reason=reason)
        )

    total_req_count = len(REQUIRED_MVP_FIELDS) + 1
    completeness_rate = populated_count / total_req_count
    completeness_score = round(completeness_rate * 100.0, 1)

    # 2. Format Compliance (Character Limits)
    format_checks_passed = 0
    format_checks_total = 0
    for field, limit in FIELD_CHAR_LIMITS.items():
        val = record.get(field)
        if val:
            format_checks_total += 1
            if len(str(val)) <= limit:
                format_checks_passed += 1
            else:
                reason = f"Field '{field}' exceeds char limit ({len(str(val))} > {limit})"
                reasons.append(reason)
                structured_errors.append(
                    StructuredValidationError(
                        field=field, status="FAIL", value=str(val), reason=reason
                    )
                )

    format_rate = (format_checks_passed / format_checks_total) if format_checks_total > 0 else 1.0
    format_score = round(format_rate * 100.0, 1)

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
                reason = f"Attribute '{attr_label}' has invalid non-LOV value '{meta.get('value')}'"
                reasons.append(reason)
                structured_errors.append(
                    StructuredValidationError(
                        field=attr_label,
                        status="FAIL",
                        value=meta.get("value"),
                        reason=reason,
                        suggested_values=meta.get("suggested_values", [])
                    )
                )

            if meta.get("source") == "evidence":
                evidence_count += 1
    else:
        lov_valid_count = 1
        total_attrs = 1

    lov_validity_rate = (lov_valid_count / total_attrs) if total_attrs > 0 else 1.0
    lov_score = round(lov_validity_rate * 100.0, 1)

    evidence_rate = (evidence_count / total_attrs) if total_attrs > 0 else 0.0
    evidence_status = record.get("evidence_status", "none")
    if evidence_status == "verified":
        evidence_score = 90.0 if evidence_count == 0 else min(100.0, 90.0 + evidence_rate * 10.0)
    else:
        evidence_score = 0.0

    # 4. Entity Resolution Confidence Score
    mfr_score = float(record.get("mfr_match_score", 100.0))
    brand_score = float(record.get("brand_match_score", 100.0))
    entity_score = round((mfr_score + brand_score) / 2.0, 1)

    if mfr_score < 60.0:
        reasons.append("Manufacturer resolution score below 60 threshold")
    if brand_score < 60.0:
        reasons.append("Brand resolution score below 60 threshold")

    # 5. Content Consistency (Hallucination Control)
    consistency_passed = True
    if content_meta:
        consistency_passed = content_meta.get("consistency_passed", True)
        flags = content_meta.get("consistency_flags", [])
        for flag in flags:
            reasons.append(f"Consistency flag: {flag}")
            structured_errors.append(
                StructuredValidationError(field="Content Consistency", status="FAIL", reason=flag)
            )

    consistency_score = 100.0 if consistency_passed else 50.0

    # 6. Overall Weighted Quality Score
    overall_score = (
        0.20 * completeness_score +
        0.25 * lov_score +
        0.20 * entity_score +
        0.15 * (evidence_score if evidence_status == "verified" else (lov_score * 0.5 + completeness_score * 0.5)) +
        0.10 * format_score +
        0.10 * consistency_score
    )
    overall_score = round(min(100.0, max(0.0, overall_score)), 1)

    # Verification threshold
    is_verified = (
        overall_score >= 75.0 and
        completeness_rate >= 0.80 and
        lov_validity_rate >= 0.85 and
        consistency_passed and
        mfr_score >= 60.0
    )

    status = "VERIFIED" if is_verified else "HUMAN_REVIEW_REQUIRED"

    breakdown = QualityScoreBreakdown(
        completeness=completeness_score,
        lov_compliance=lov_score,
        entity_resolution=entity_score,
        evidence=evidence_score,
        format=format_score,
        content_consistency=consistency_score,
    )

    return ValidationReport(
        quality_score=overall_score,
        status=status,
        reasons=reasons,
        structured_errors=structured_errors,
        breakdown=breakdown,
        evidence_coverage_rate=round(evidence_rate, 2),
        lov_validity_rate=round(lov_validity_rate, 2),
        format_compliance_rate=round(format_rate, 2),
        field_completeness_rate=round(completeness_rate, 2),
    )
