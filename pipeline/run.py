from typing import Dict, Any, Optional
from pydantic import BaseModel, Field

from pipeline.clean import clean_input_row, CleanedRow
from pipeline.parse import parse_product_description, ParsedHints
from pipeline.entity_resolution import EntityResolutionEngine, EntityMatchResult
from pipeline.classify import classify_fittings_product, ClassificationResult
from pipeline.evidence_retrieval import retrieve_manufacturer_evidence, EvidenceResult
from pipeline.attribute_extraction import extract_fittings_attributes, ExtractedAttributeValue
from pipeline.content_generate import generate_templated_content, GeneratedContent
from pipeline.validate import validate_enriched_product, ValidationReport


class EnrichedProductRecord(BaseModel):
    # Core Metadata
    raw_row: Dict[str, Any]
    cleaned_row: CleanedRow
    parsed_hints: ParsedHints
    entity_resolution: EntityMatchResult
    classification: ClassificationResult
    evidence: EvidenceResult
    extracted_attributes: Dict[str, ExtractedAttributeValue]
    generated_content: GeneratedContent
    validation: ValidationReport

    # Delivery Format Compatible Flat Record
    flat_record: Dict[str, Any]


class ProductEnrichmentPipeline:
    def __init__(self, master_mfrs: Optional[list] = None, master_brands: Optional[list] = None):
        self.entity_engine = EntityResolutionEngine(master_mfrs=master_mfrs, master_brands=master_brands)

    def process_row(self, raw_row: Dict[str, Any]) -> EnrichedProductRecord:
        """
        Executes complete 9-stage Product Intelligence Enrichment Pipeline.
        Returns full structured record and delivery-format flat dict.
        """
        # Stage 1: Input Cleaner
        cleaned = clean_input_row(raw_row)

        # Stage 2: Product Parser
        hints = parse_product_description(cleaned.part_desc, mfg_part_num=cleaned.mfg_part_num)

        # Stage 3: Entity Resolution
        entities = self.entity_engine.resolve_entities(raw_mfr=cleaned.part_manuf, raw_brand=cleaned.brand_candidate_raw)

        # Stage 4: Fittings Classification
        classification = classify_fittings_product(cleaned.part_desc, type_guess=hints.product_type_guess)

        # Stage 5: Manufacturer Evidence Retrieval (RAG)
        evidence = retrieve_manufacturer_evidence(entities.manufacturer_name, mpn=hints.mpn or cleaned.mfg_part_num)

        # Stage 6 & Stage 7: LOV-Constrained Attribute Extraction & Deterministic Normalization
        attributes = extract_fittings_attributes(cleaned.part_desc, hints)

        # Intermediate record for Content Generator
        interim = {
            "MANUFACTURER_NAME": entities.manufacturer_name,
            "MANUFACTURER_CODE": entities.manufacturer_code,
            "BRAND_NAME": entities.brand_name,
            "BRAND_CODE": entities.brand_code,
            "MANUFACTURER_PART_NUMBER": hints.mpn or cleaned.mfg_part_num,
            "Classpath": classification.classpath,
            "Fitting Type": attributes.get("Fitting Type", ExtractedAttributeValue()).value,
            "Connection Type": attributes.get("Connection Type", ExtractedAttributeValue()).value,
            "Connection Size": attributes.get("Connection Size", ExtractedAttributeValue()).formatted_value or attributes.get("Connection Size", ExtractedAttributeValue()).value,
            "Material": attributes.get("Material", ExtractedAttributeValue()).value,
            "Pressure Rating": attributes.get("Pressure Rating", ExtractedAttributeValue()).formatted_value or attributes.get("Pressure Rating", ExtractedAttributeValue()).value,
            "evidence_status": evidence.evidence_status,
            "mfr_match_score": entities.mfr_match_score,
            "brand_match_score": entities.brand_match_score,
        }

        # Stage 8: Content Generator
        generated = generate_templated_content(interim)

        # Assemble final flat record matching UniHack Delivery Format
        flat_record = {
            # Source inputs
            "Mfg_Part_Num": raw_row.get("Mfg_Part_Num"),
            "Part_Desc": raw_row.get("Part_Desc"),
            "E1_Brand": raw_row.get("E1_Brand"),
            "Unilog_Brand": raw_row.get("Unilog_Brand"),
            "DIB_Brand": raw_row.get("DIB_Brand"),
            "Part_Manuf": raw_row.get("Part_Manuf"),

            # Enriched Resolved Entities
            "MANUFACTURER_NAME": entities.manufacturer_name,
            "MANUFACTURER_CODE": entities.manufacturer_code,
            "BRAND_NAME": entities.brand_name,
            "BRAND_CODE": entities.brand_code,
            "MANUFACTURER_PART_NUMBER": hints.mpn or cleaned.mfg_part_num,

            # Enriched Classification Taxonomy
            "Dept": classification.dept,
            "Class": classification.class_name,
            "Fine": classification.fine,
            "Classpath": classification.classpath,

            # Enriched Descriptions & Titles
            "Product Name": generated.product_name,
            "INVOICE_DESC": generated.invoice_desc,
            "MOBILE_DESC": generated.mobile_desc,
            "SHORT_DESC": generated.short_desc,
            "LONG_DESC1": generated.long_desc1,
            "MARKETING_DESCRIPTION": generated.marketing_description,

            # Extracted Core Attributes
            "Fitting Type": attributes.get("Fitting Type", ExtractedAttributeValue()).value,
            "Connection Type": attributes.get("Connection Type", ExtractedAttributeValue()).value,
            "Connection Size": attributes.get("Connection Size", ExtractedAttributeValue()).formatted_value or attributes.get("Connection Size", ExtractedAttributeValue()).value,
            "Material": attributes.get("Material", ExtractedAttributeValue()).value,
            "Pressure Rating": attributes.get("Pressure Rating", ExtractedAttributeValue()).formatted_value or attributes.get("Pressure Rating", ExtractedAttributeValue()).value,
        }

        # Stage 9: Validation & Quality Scoring Engine
        attrs_meta = {k: v.dict() for k, v in attributes.items()}
        validation = validate_enriched_product(flat_record, attributes_meta=attrs_meta)

        # Attach validation metadata to flat record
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
