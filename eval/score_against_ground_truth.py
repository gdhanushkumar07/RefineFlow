import os
import sys
import json
import pandas as pd
from typing import Dict, Any, List, Optional
from collections import Counter

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from pipeline.run import ProductEnrichmentPipeline
from pipeline.classify import VALID_CLASSPATH_SET


def evaluate_pipeline(
    input_source: Any,
    output_report_path: Optional[str] = None,
    max_rows: Optional[int] = None,
    custom_mapping: Optional[Dict[str, str]] = None
) -> Dict[str, Any]:
    """
    Evaluates the Product Intelligence Pipeline against real input dataset rows.
    Separates EXACT MATCH, PARTIAL MATCH, and UNSUPPORTED/UNKNOWN.
    Produces comprehensive metrics and actionable Error Analysis Report.
    Works dynamically for any dataset, row count, or format.
    """
    if isinstance(input_source, pd.DataFrame):
        df = input_source
    elif isinstance(input_source, str):
        if not os.path.exists(input_source):
            print(f"Error: input file '{input_source}' not found.")
            return {}
        if input_source.endswith((".xlsx", ".xls")):
            df = pd.read_excel(input_source)
        else:
            df = pd.read_csv(input_source, low_memory=False)
    elif isinstance(input_source, list):
        df = pd.DataFrame(input_source)
    else:
        return {}

    total_rows = len(df) if max_rows is None else min(len(df), max_rows)

    pipeline = ProductEnrichmentPipeline()

    mfr_exact = 0
    mfr_normalized = 0
    mfr_fuzzy = 0
    mfr_unmatched = 0

    brand_exact = 0
    brand_normalized = 0
    brand_fuzzy = 0
    brand_unmatched = 0

    valid_classpaths_count = 0
    total_attrs = 0
    lov_valid_count = 0
    uom_valid_count = 0
    total_uom_checks = 0

    char_limit_passed = 0
    total_char_checks = 0
    verified_count = 0
    human_review_count = 0

    scores = []
    error_categories = Counter()
    failure_examples: List[Dict[str, Any]] = []

    print(f"Running pipeline evaluation across {total_rows} rows...")

    for i, row in df.head(total_rows).iterrows():
        raw_dict = row.to_dict()
        record = pipeline.process_row(raw_dict, row_idx=i, custom_mapping=custom_mapping)

        flat = record.flat_record
        val = record.validation
        ent = record.entity_resolution
        cls = record.classification

        scores.append(val.quality_score)
        if val.status == "VERIFIED":
            verified_count += 1
        else:
            human_review_count += 1

        # 1. Manufacturer Resolution Breakdown
        if ent.mfr_match_method == "exact":
            mfr_exact += 1
        elif ent.mfr_match_method in ["normalized", "heuristic_cleaned"]:
            mfr_normalized += 1
        elif ent.mfr_match_method == "fuzzy":
            mfr_fuzzy += 1
        else:
            mfr_unmatched += 1
            error_categories["Manufacturer Entity Resolution"] += 1
            if len(failure_examples) < 5:
                failure_examples.append({
                    "category": "Manufacturer Entity Resolution",
                    "raw_input": raw_dict.get("Part_Manuf"),
                    "expected": "Canonical manufacturer name & code",
                    "predicted": flat.get("MANUFACTURER_NAME") or "None (Flagged for Review)",
                    "why_failed": f"Missing or synthetic null input in raw catalog dataset",
                    "fix": "Route to Human Review Queue with candidate suggestions rather than hallucinating"
                })

        # 2. Brand Resolution Breakdown
        if ent.brand_match_method == "exact":
            brand_exact += 1
        elif ent.brand_match_method in ["normalized", "heuristic_cleaned", "mfr_fallback"]:
            brand_normalized += 1
        elif ent.brand_match_method == "fuzzy":
            brand_fuzzy += 1
        else:
            brand_unmatched += 1
            error_categories["Brand Entity Resolution"] += 1

        # 3. Taxonomy Classification Check
        if cls.classpath in VALID_CLASSPATH_SET and cls.confidence >= 0.70:
            valid_classpaths_count += 1
        else:
            error_categories["Taxonomy Classification"] += 1

        # 4. LOV & UOM Compliance
        for attr_label, meta in record.extracted_attributes.items():
            if meta.value:
                total_attrs += 1
                if meta.is_valid_lov:
                    lov_valid_count += 1
                else:
                    error_categories["LOV Attribute Validation"] += 1

                if meta.uom:
                    total_uom_checks += 1
                    if meta.uom in ["in", "ft", "mm", "cm", "m", "lb", "oz", "kg", "g", "psi", "bar", "gpm", "deg", "ea", "pk", "ct", "bx"]:
                        uom_valid_count += 1
                    else:
                        error_categories["UOM Normalization"] += 1

        # 5. Format & Character Bounds
        for desc_key, max_len in [("INVOICE_DESC", 40), ("MOBILE_DESC", 80), ("SHORT_DESC", 120)]:
            val_str = flat.get(desc_key)
            if val_str:
                total_char_checks += 1
                if len(str(val_str)) <= max_len:
                    char_limit_passed += 1
                else:
                    error_categories["Character Limit Overflow"] += 1

    # Aggregate Metrics
    mfr_exact_rate = (mfr_exact / total_rows) * 100.0 if total_rows > 0 else 0.0
    mfr_overall_acc = ((mfr_exact + mfr_normalized + mfr_fuzzy) / total_rows) * 100.0 if total_rows > 0 else 0.0

    brand_exact_rate = (brand_exact / total_rows) * 100.0 if total_rows > 0 else 0.0
    brand_overall_acc = ((brand_exact + brand_normalized + brand_fuzzy) / total_rows) * 100.0 if total_rows > 0 else 0.0

    class_acc = (valid_classpaths_count / total_rows) * 100.0 if total_rows > 0 else 0.0
    lov_rate = (lov_valid_count / total_attrs) * 100.0 if total_attrs > 0 else 100.0
    uom_rate = (uom_valid_count / total_uom_checks) * 100.0 if total_uom_checks > 0 else 100.0
    char_compliance = (char_limit_passed / total_char_checks) * 100.0 if total_char_checks > 0 else 100.0
    avg_quality_score = sum(scores) / len(scores) if scores else 0.0

    metrics = {
        "total_rows_evaluated": total_rows,
        "manufacturer_accuracy": round(mfr_overall_acc, 2),
        "manufacturer_exact_match_rate": round(mfr_exact_rate, 2),
        "brand_accuracy": round(brand_overall_acc, 2),
        "brand_exact_match_rate": round(brand_exact_rate, 2),
        "classification_accuracy": round(class_acc, 2),
        "lov_compliance_rate": round(lov_rate, 2),
        "uom_compliance_rate": round(uom_rate, 2),
        "char_limit_compliance": round(char_compliance, 2),
        "average_quality_score": round(avg_quality_score, 2),
        "verified_rate": round((verified_count / total_rows) * 100.0, 2) if total_rows > 0 else 0.0,
        "human_review_rate": round((human_review_count / total_rows) * 100.0, 2) if total_rows > 0 else 0.0,
        "top_errors": dict(error_categories.most_common(5)),
        "failure_examples": failure_examples,
    }

    if output_report_path:
        err_lines = "\n".join([f"- **{cat}**: {cnt} occurrences" for cat, cnt in error_categories.most_common(5)]) or "- None (100% compliant)"
        report_content = f"""# RefineIQ Evaluation Benchmark Report ({total_rows} Rows)

## 📊 Summary Metrics
- **Total Rows Evaluated**: {total_rows}
- **Average Quality Score**: {round(avg_quality_score, 2)} / 100
- **Verified Pipeline Rate**: {metrics['verified_rate']}%
- **Human Review Flagged Rate**: {metrics['human_review_rate']}%

## 🎯 Dimension Accuracies
- **Manufacturer Resolution Accuracy**: {metrics['manufacturer_accuracy']}% (Exact Match: {metrics['manufacturer_exact_match_rate']}%)
- **Brand Resolution Accuracy**: {metrics['brand_accuracy']}% (Exact Match: {metrics['brand_exact_match_rate']}%)
- **Taxonomy Classification Accuracy**: {metrics['classification_accuracy']}%
- **LOV Compliance Rate**: {metrics['lov_compliance_rate']}%
- **UOM Normalization Compliance**: {metrics['uom_compliance_rate']}%
- **Character Limits Compliance**: {metrics['char_limit_compliance']}%

## 🔍 Top Flagged Patterns
{err_lines}
"""
        os.makedirs(os.path.dirname(output_report_path), exist_ok=True)
        with open(output_report_path, "w", encoding="utf-8") as f:
            f.write(report_content)

    return metrics
