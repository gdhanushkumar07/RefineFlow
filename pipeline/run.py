from typing import Dict, Any, Optional
from pydantic import BaseModel, Field

from pipeline.clean import clean_input_row, CleanedRow
from pipeline.parse import parse_product_description, ParsedHints
from pipeline.entity_resolution import EntityResolutionEngine, EntityMatchResult
from pipeline.classify import classify_fittings_product, ClassificationResult
from pipeline.evidence_retrieval import retrieve_manufacturer_evidence, EvidenceResult
from pipeline.attribute_extraction import extract_category_attributes, ExtractedAttributeValue
from pipeline.content_generate import generate_templated_content, GeneratedContent
from pipeline.validate import validate_enriched_product, ValidationReport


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


class ProductEnrichmentPipeline:
    def __init__(self, master_mfrs: Optional[list] = None, master_brands: Optional[list] = None):
        self.entity_engine = EntityResolutionEngine(master_mfrs=master_mfrs, master_brands=master_brands)

    def process_row(self, raw_row: Dict[str, Any]) -> EnrichedProductRecord:
        """
        Executes complete 9-stage Product Intelligence Enrichment Pipeline.
        Supports both Fittings and Faucets categories.
        """
        # Stage 1: Input Cleaner
        cleaned = clean_input_row(raw_row)

        # Stage 2: Product Parser
        hints = parse_product_description(cleaned.part_desc, mfg_part_num=cleaned.mfg_part_num)

        # Stage 3: Entity Resolution
        entities = self.entity_engine.resolve_entities(raw_mfr=cleaned.part_manuf, raw_brand=cleaned.brand_candidate_raw)

        # Stage 4: Classification
        classification = classify_fittings_product(cleaned.part_desc, type_guess=hints.product_type_guess)

        # Stage 5: Manufacturer Evidence Retrieval (RAG)
        evidence = retrieve_manufacturer_evidence(entities.manufacturer_name, mpn=hints.mpn or cleaned.mfg_part_num)

        # Stage 6 & Stage 7: Category LOV Extraction & Normalization
        category = "Faucets" if "FAUCETS" in classification.classpath else "Fittings"
        attributes = extract_category_attributes(cleaned.part_desc, hints, category=category)

        # Intermediate record for Content Generator
        primary_type_attr = attributes.get("Fitting Type") or attributes.get("Faucet Type") or ExtractedAttributeValue(value="Product")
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

        # Stage 8: Content Generator
        generated = generate_templated_content(interim)

        # Assemble flat record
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

        # Stage 9: Validation & Quality Scoring
        attrs_meta = {k: v.model_dump() for k, v in attributes.items()}
        validation = validate_enriched_product(flat_record, attributes_meta=attrs_meta)

        flat_record["QUALITY_SCORE"] = validation.quality_score
        flat_record["ENRICHMENT_STATUS"] = validation.status
        flat_record["REVIEW_REASONS"] = "; ".join(validation.reasons)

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
        )
