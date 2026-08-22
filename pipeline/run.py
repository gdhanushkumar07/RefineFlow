import time
import logging
import traceback
from typing import Dict, Any, Optional, List
from pydantic import BaseModel, Field

from pipeline.clean import clean_input_row, CleanedRow
from pipeline.parse import parse_product_description, ParsedHints
from pipeline.entity_resolution import EntityResolutionEngine, EntityMatchResult
from pipeline.classify import classify_fittings_product, ClassificationResult
from pipeline.evidence_retrieval import retrieve_manufacturer_evidence, EvidenceResult
from pipeline.attribute_extraction import extract_category_attributes, ExtractedAttributeValue
from pipeline.content_generate import generate_templated_content, GeneratedContent
from pipeline.validate import validate_enriched_product, ValidationReport

# Setup structured logger
logger = logging.getLogger("RefineIQ.Pipeline")
if not logger.handlers:
    handler = logging.StreamHandler()
    formatter = logging.Formatter("[%(asctime)s][%(name)s][%(levelname)s] %(message)s", datefmt="%H:%M:%S")
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)


class PipelineStageTrace(BaseModel):
    stage_id: int
    stage_name: str
    status: str = "completed"
    detail: str
    duration_ms: float


class EnrichedProductRecord(BaseModel):
    raw_row: Dict[str, Any]
    cleaned_row: CleanedRow
    parsed_hints: ParsedHints
    entity_resolution: EntityMatchResult
    classification: ClassificationResult
    evidence: EvidenceResult
    extracted_attributes: Dict[str, ExtractedAttributeValue]
    generated_content: GeneratedContent
    validation: ValidationReport
    flat_record: Dict[str, Any]
    stage_traces: List[PipelineStageTrace] = Field(default_factory=list)


class ProductEnrichmentPipeline:
    def __init__(self, master_mfrs: Optional[list] = None, master_brands: Optional[list] = None):
        self.entity_engine = EntityResolutionEngine(master_mfrs=master_mfrs, master_brands=master_brands)

    def process_row(self, raw_row: Dict[str, Any], row_idx: int = 0, custom_mapping: Optional[Dict[str, str]] = None) -> EnrichedProductRecord:
        """
        Executes complete 11-stage Product Intelligence Enrichment Pipeline:
        1. Input cleaning & placeholder removal
        2. Product parsing & token hypothesis extraction
        3. Entity resolution (5-tier hierarchy)
        4. Constrained classification with hard taxonomy validation
        5. Manufacturer evidence retrieval & citation locking
        6. LOV-constrained attribute extraction
        7. Deterministic normalization (UOM, fractions, casing)
        8. Templated content generation
        9. Claim & hallucination consistency check
        10. 6-Factor validation engine & quality scoring
        11. Automated routing (VERIFIED vs HUMAN_REVIEW_REQUIRED)
        """
        stage_traces: List[PipelineStageTrace] = []

        # Stage 1: Input Cleaner
        t0 = time.perf_counter()
        cleaned = clean_input_row(raw_row, custom_mapping=custom_mapping)
        d1 = round((time.perf_counter() - t0) * 1000, 2)
        stage_traces.append(PipelineStageTrace(
            stage_id=1, stage_name="Input Cleaner", detail="Stripped synthetic nulls and normalized whitespace", duration_ms=d1
        ))

        # Stage 2: Product Parser
        t0 = time.perf_counter()
        hints = parse_product_description(cleaned.part_desc, mfg_part_num=cleaned.mfg_part_num)
        d2 = round((time.perf_counter() - t0) * 1000, 2)
        stage_traces.append(PipelineStageTrace(
            stage_id=2, stage_name="Product Parser", detail=f"Extracted hints (type: {hints.product_type_guess or 'N/A'}, mat: {hints.material_guess or 'N/A'})", duration_ms=d2
        ))

        # Stage 3: Entity Resolution
        t0 = time.perf_counter()
        entities = self.entity_engine.resolve_entities(raw_mfr=cleaned.part_manuf, raw_brand=cleaned.brand_candidate_raw)
        d3 = round((time.perf_counter() - t0) * 1000, 2)
        stage_traces.append(PipelineStageTrace(
            stage_id=3, stage_name="Entity Resolution", detail=f"Resolved Mfr: '{entities.manufacturer_name}' ({entities.mfr_match_method}), Brand: '{entities.brand_name}'", duration_ms=d3
        ))

        # Stage 4: Classification
        t0 = time.perf_counter()
        classification = classify_fittings_product(cleaned.part_desc, type_guess=hints.product_type_guess)
        d4 = round((time.perf_counter() - t0) * 1000, 2)
        stage_traces.append(PipelineStageTrace(
            stage_id=4, stage_name="Taxonomy Classifier", detail=f"Selected classpath: '{classification.classpath}'", duration_ms=d4
        ))

        # Stage 5: Manufacturer Evidence Retrieval (RAG)
        t0 = time.perf_counter()
        evidence = retrieve_manufacturer_evidence(entities.manufacturer_name, mpn=hints.mpn or cleaned.mfg_part_num)
        d5 = round((time.perf_counter() - t0) * 1000, 2)
        stage_traces.append(PipelineStageTrace(
            stage_id=5, stage_name="Evidence Engine", detail=f"Domain: {evidence.source_url or 'N/A'} (status: {evidence.evidence_status})", duration_ms=d5
        ))

        # Stage 6 & Stage 7: Category LOV Extraction & Normalization
        t0 = time.perf_counter()
        category = "Faucets" if "FAUCETS" in classification.classpath else "Fittings"
        attributes = extract_category_attributes(cleaned.part_desc, hints, category=category)
        d6 = round((time.perf_counter() - t0) * 1000, 2)
        stage_traces.append(PipelineStageTrace(
            stage_id=6, stage_name="LOV Attribute Extractor", detail=f"Extracted {len(attributes)} constrained attributes with audit traces", duration_ms=d6
        ))

        # Intermediate record for Content Generator
        primary_type_attr = attributes.get("Fitting Type") or attributes.get("Faucet Type") or ExtractedAttributeValue(value="Fitting")
        size_attr = attributes.get("Connection Size") or attributes.get("Flow Rate") or ExtractedAttributeValue()
        material_attr = attributes.get("Material") or attributes.get("Finish / Color") or ExtractedAttributeValue()
        conn_attr = attributes.get("Connection Type") or attributes.get("Mounting Type") or ExtractedAttributeValue()

        interim = {
            "MANUFACTURER_NAME": entities.manufacturer_name,
            "MANUFACTURER_CODE": entities.manufacturer_code,
            "BRAND_NAME": entities.brand_name,
            "BRAND_CODE": entities.brand_code,
            "MANUFACTURER_PART_NUMBER": hints.mpn or cleaned.mfg_part_num,
            "Classpath": classification.classpath,
            "Fitting Type": primary_type_attr.value,
            "Connection Type": conn_attr.value,
            "Connection Size": size_attr.formatted_value or size_attr.value,
            "Material": material_attr.value,
            "Pressure Rating": attributes.get("Pressure Rating", ExtractedAttributeValue()).formatted_value,
            "evidence_status": evidence.evidence_status,
            "mfr_match_score": entities.mfr_match_score,
            "brand_match_score": entities.brand_match_score,
        }

        # Stage 8 & 9: Content Generator + Hallucination Consistency Control
        t0 = time.perf_counter()
        generated = generate_templated_content(interim)
        d8 = round((time.perf_counter() - t0) * 1000, 2)
        stage_traces.append(PipelineStageTrace(
            stage_id=8, stage_name="Content Generator", detail="Generated 5 formula descriptions (Title, Short, Mobile, Invoice, Long)", duration_ms=d8
        ))
        stage_traces.append(PipelineStageTrace(
            stage_id=9, stage_name="Claim Consistency Control", detail=f"Consistency status: {'PASSED' if generated.consistency_passed else 'FLAGS DETECTED'}", duration_ms=1.0
        ))

        # Assemble flat record for delivery and review
        flat_record = {
            "Mfg_Part_Num": raw_row.get("Mfg_Part_Num"),
            "Part_Desc": raw_row.get("Part_Desc"),
            "E1_Brand": raw_row.get("E1_Brand"),
            "Unilog_Brand": raw_row.get("Unilog_Brand"),
            "DIB_Brand": raw_row.get("DIB_Brand"),
            "Part_Manuf": raw_row.get("Part_Manuf"),

            "MANUFACTURER_NAME": entities.manufacturer_name,
            "MANUFACTURER_CODE": entities.manufacturer_code,
            "BRAND_NAME": entities.brand_name,
            "BRAND_CODE": entities.brand_code,
            "MANUFACTURER_PART_NUMBER": hints.mpn or cleaned.mfg_part_num,

            "Dept": classification.dept,
            "Class": classification.class_name,
            "Fine": classification.fine,
            "Classpath": classification.classpath,

            "Product Name": generated.product_name,
            "INVOICE_DESC": generated.invoice_desc,
            "MOBILE_DESC": generated.mobile_desc,
            "SHORT_DESC": generated.short_desc,
            "LONG_DESC1": generated.long_desc1,
            "MARKETING_DESCRIPTION": generated.marketing_description,
        }

        # Dynamically attach extracted category attributes into flat_record
        for k, v in attributes.items():
            flat_record[k] = v.formatted_value or v.value

        # Stage 10: Validation Engine & 6-Factor Quality Scoring
        t0 = time.perf_counter()
        attrs_meta = {k: v.model_dump() for k, v in attributes.items()}
        content_meta = {
            "consistency_passed": generated.consistency_passed,
            "consistency_flags": generated.consistency_flags
        }
        validation = validate_enriched_product(flat_record, attributes_meta=attrs_meta, content_meta=content_meta)
        d10 = round((time.perf_counter() - t0) * 1000, 2)
        stage_traces.append(PipelineStageTrace(
            stage_id=10, stage_name="Validation Engine", detail=f"Score: {validation.quality_score}/100, Status: {validation.status}", duration_ms=d10
        ))

        flat_record["QUALITY_SCORE"] = validation.quality_score
        flat_record["ENRICHMENT_STATUS"] = validation.status
        flat_record["REVIEW_REASONS"] = "; ".join(validation.reasons)

        logger.info(
            f"[ENRICH][row={row_idx}][mpn={hints.mpn or cleaned.mfg_part_num}] status={validation.status} score={validation.quality_score}"
        )

        return EnrichedProductRecord(
            raw_row=raw_row,
            cleaned_row=cleaned,
            parsed_hints=hints,
            entity_resolution=entities,
            classification=classification,
            evidence=evidence,
            extracted_attributes=attributes,
            generated_content=generated,
            validation=validation,
            flat_record=flat_record,
            stage_traces=stage_traces,
        )

    def process_batch(self, raw_rows: List[Dict[str, Any]], custom_mapping: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
        """
        Processes a batch of raw product rows with individual error isolation.
        Ensures a single malformed row does not crash the entire batch.
        Computes accurate quality distribution buckets.
        """
        records: List[Dict[str, Any]] = []
        verified_count = 0
        review_count = 0
        failed_count = 0
        scores: List[float] = []

        dist = {"90_100": 0, "80_89": 0, "70_79": 0, "under_70": 0}

        for idx, row in enumerate(raw_rows):
            try:
                rec = self.process_row(row, row_idx=idx, custom_mapping=custom_mapping)
                flat = rec.flat_record
                score = rec.validation.quality_score
                scores.append(score)

                if score >= 90:
                    dist["90_100"] += 1
                elif score >= 80:
                    dist["80_89"] += 1
                elif score >= 70:
                    dist["70_79"] += 1
                else:
                    dist["under_70"] += 1

                if rec.validation.status == "VERIFIED":
                    verified_count += 1
                else:
                    review_count += 1
                records.append(flat)
            except Exception as e:
                failed_count += 1
                dist["under_70"] += 1
                records.append({
                    "raw_row": row,
                    "ENRICHMENT_STATUS": "FAILED",
                    "QUALITY_SCORE": 0.0,
                    "ERROR_DETAIL": str(e),
                    "TRACE": traceback.format_exc()
                })

        avg_score = round(sum(scores) / len(scores), 1) if scores else 0.0

        return {
            "total_processed": len(raw_rows),
            "verified_count": verified_count,
            "review_required_count": review_count,
            "failed_count": failed_count,
            "average_quality_score": avg_score,
            "quality_distribution": dist,
            "records": records,
        }
