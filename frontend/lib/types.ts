export interface ProductInputRow {
  Mfg_Part_Num?: string | null;
  Part_Desc?: string | null;
  E1_Brand?: string | null;
  Unilog_Brand?: string | null;
  DIB_Brand?: string | null;
  Part_Manuf?: string | null;
}

export interface PresetItem {
  id: string;
  tag: string;
  name: string;
  row: ProductInputRow;
}

export interface ExtractedAttributeValue {
  value: string | null;
  raw_token: string | null;
  uom: string | null;
  formatted_value: string | null;
  source: string;
  confidence: number;
  is_valid_lov: boolean;
  rule_applied: string;
  candidates: string[];
  why_explanation: string;
}

export interface EvidenceChunk {
  chunk_id: string;
  text: string;
  source_url: string;
  confidence: number;
}

export interface EvidenceCitation {
  attribute: string;
  value: string;
  source_type: string;
  source_url: string;
  evidence_text: string;
  confidence: number;
}

export interface EvidenceResult {
  evidence_status: "verified" | "unverified" | "none";
  source_url: string | null;
  chunks: EvidenceChunk[];
  extracted_evidence_attributes: Record<string, string>;
  attribute_citations: EvidenceCitation[];
}

export interface EntityResolution {
  manufacturer_name: string | null;
  manufacturer_code: string | null;
  brand_name: string | null;
  brand_code: string | null;
  mfr_match_method: string;
  mfr_match_score: number;
  brand_match_method: string;
  brand_match_score: number;
}

export interface ClassificationResult {
  dept: string;
  class_name: string;
  fine: string;
  classpath: string;
  confidence: number;
  candidate_paths: string[];
}

export interface GeneratedContent {
  product_name: string;
  invoice_desc: string;
  mobile_desc: string;
  short_desc: string;
  long_desc1?: string;
  marketing_description?: string;
  item_features?: string[];
  consistency_passed: boolean;
  consistency_flags: string[];
}

export interface StructuredValidationError {
  field: string;
  status: "PASS" | "FAIL" | "WARN";
  value: string | null;
  reason: string;
  suggested_values: string[];
}

export interface QualityScoreBreakdown {
  completeness: number;
  lov_compliance: number;
  entity_resolution: number;
  evidence: number;
  format: number;
  content_consistency: number;
}

export interface PipelineStageTrace {
  stage_id: number;
  stage_name: string;
  status: string;
  detail: string;
  duration_ms: number;
}

export interface EnrichedRecordFlat {
  Mfg_Part_Num?: string;
  Part_Desc?: string;
  MANUFACTURER_NAME?: string;
  MANUFACTURER_CODE?: string;
  BRAND_NAME?: string;
  BRAND_CODE?: string;
  MANUFACTURER_PART_NUMBER?: string;
  Dept?: string;
  Class?: string;
  Fine?: string;
  Classpath?: string;
  "Product Name"?: string;
  INVOICE_DESC?: string;
  MOBILE_DESC?: string;
  SHORT_DESC?: string;
  LONG_DESC1?: string;
  MARKETING_DESCRIPTION?: string;
  "Fitting Type"?: string;
  Material?: string;
  "Connection Type"?: string;
  "Connection Size"?: string;
  "Pressure Rating"?: string;
  "End Type"?: string;
  "Faucet Type"?: string;
  "Flow Rate"?: string;
  QUALITY_SCORE?: number;
  ENRICHMENT_STATUS?: "VERIFIED" | "HUMAN_REVIEW_REQUIRED" | "FAILED";
  REVIEW_REASONS?: string;
  [key: string]: any;
}

export interface EnrichmentResponse {
  status: "success" | "error";
  quality_score: number;
  enrichment_status: "VERIFIED" | "HUMAN_REVIEW_REQUIRED" | "FAILED";
  reasons: string[];
  structured_errors: StructuredValidationError[];
  quality_breakdown: QualityScoreBreakdown;
  stage_traces: PipelineStageTrace[];
  enriched_record: EnrichedRecordFlat;
  pipeline_details: {
    cleaned: any;
    parsed_hints: any;
    entity_resolution: EntityResolution;
    classification: ClassificationResult;
    evidence: EvidenceResult;
    extracted_attributes: Record<string, ExtractedAttributeValue>;
    generated_content: GeneratedContent;
    validation: any;
  };
}

export interface BatchResponse {
  status: string;
  total_processed: number;
  verified_count: number;
  review_required_count: number;
  failed_count: number;
  average_quality_score: number;
  quality_distribution: {
    "90_100": number;
    "80_89": number;
    "70_79": number;
    under_70: number;
  };
  records: EnrichedRecordFlat[];
}

export interface ReviewQueueItem {
  record: EnrichedRecordFlat;
  reasons: string[];
  structured_errors: StructuredValidationError[];
  candidates?: {
    manufacturer_candidates: string[];
    brand_candidates: string[];
  };
}

export interface ReviewQueueResponse {
  queue_count: number;
  items: ReviewQueueItem[];
}

export interface MetricsReportData {
  total_rows_evaluated: number;
  manufacturer_accuracy: number;
  manufacturer_exact_match_rate: number;
  brand_accuracy: number;
  brand_exact_match_rate: number;
  classification_accuracy: number;
  lov_compliance_rate: number;
  uom_compliance_rate: number;
  char_limit_compliance: number;
  average_quality_score: number;
  verified_rate: number;
  human_review_rate: number;
  top_errors: Record<string, number>;
  failure_examples: Array<{
    category: string;
    raw_input: string;
    expected: string;
    predicted: string;
    why_failed: string;
    fix: string;
  }>;
}

export interface HealthResponse {
  status: string;
  service: string;
  supported_categories: string[];
  primary_demo_category: string;
  version: string;
  engines: {
    ai_engine: string;
    reference_data: string;
    evidence_engine: string;
  };
}
