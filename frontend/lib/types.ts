export interface ColumnMapping {
  mpn?: string | null;
  description?: string | null;
  manufacturer?: string | null;
  brand?: string | null;
}

export interface DatasetMetadata {
  id: string;
  name: string;
  filename: string;
  filepath: string;
  file_format: string; // CSV or XLSX
  sheet_names?: string[];
  selected_sheet?: string | null;
  role: string; // PRODUCT_INPUT, REFERENCE_MASTER, GROUND_TRUTH, LOOKUP
  total_rows: number;
  columns: string[];
  recognized_mapping: ColumnMapping;
  schema_confidence: number;
  has_ground_truth: boolean;
  ground_truth_path?: string | null;
  detected_category: string;
  is_demo: boolean;
  created_at?: string;
}

export interface DatasetPreviewResponse {
  metadata: DatasetMetadata;
  preview_rows: Record<string, any>[];
  columns: string[];
  mapping: ColumnMapping;
}

export interface ReferenceItem {
  id: string;
  name: string;
  filename: string;
  type: string;
  category: string;
  records_count: number;
  status: string; // LOADED, NOT_FOUND
  description: string;
}

export interface ProductInputRow {
  Mfg_Part_Num?: string | null;
  Part_Desc?: string | null;
  E1_Brand?: string | null;
  Unilog_Brand?: string | null;
  DIB_Brand?: string | null;
  Part_Manuf?: string | null;
  [key: string]: any;
}

export interface PresetItem {
  id: string;
  tag: string;
  name: string;
  row: ProductInputRow;
}

export interface CleanedRowData {
  raw_row: Record<string, any>;
  mfg_part_num?: string | null;
  part_desc?: string | null;
  e1_brand?: string | null;
  unilog_brand?: string | null;
  dib_brand?: string | null;
  part_manuf?: string | null;
  brand_candidate_raw?: string | null;
}

export interface ParsedHintsData {
  mpn?: string | null;
  size_fraction?: string | null;
  size_decimal?: number | null;
  material_guess?: string | null;
  product_type_guess?: string | null;
  connection_types: string[];
  angle?: string | null;
}

export interface EntityResolutionData {
  manufacturer_name: string;
  manufacturer_code?: string | null;
  brand_name: string;
  mfr_confidence: number;
  brand_confidence: number;
  mfr_match_method: string;
  brand_match_method: string;
}

export interface ClassificationData {
  classpath: string;
  category: string;
  confidence: number;
  is_verified_classpath: boolean;
}

export interface EvidenceChunk {
  text: string;
  attributes_supported: string[];
  confidence: number;
}

export interface EvidenceResult {
  source_url?: string | null;
  evidence_status: string;
  chunks: EvidenceChunk[];
  cited_attributes: Record<string, string>;
  search_query?: string | null;
}

export interface ExtractedAttributeValue {
  value: string;
  confidence: number;
  source: string;
  raw_token?: string | null;
  uom?: string | null;
  formatted_value?: string | null;
  is_valid_lov: boolean;
  rule_applied?: string | null;
  why_explanation?: string | null;
}

export interface GeneratedContentData {
  product_name: string;
  short_desc: string;
  mobile_desc: string;
  invoice_desc: string;
  long_desc: string;
  format_compliance: boolean;
  hallucination_check_passed: boolean;
  inconsistencies: string[];
}

export interface StructuredValidationError {
  field: string;
  reason: string;
  severity: "critical" | "warning" | "info";
}

export interface QualityScoreBreakdown {
  entity_resolution: number;
  lov_compliance: number;
  evidence: number;
  format: number;
  content_consistency: number;
}

export interface ValidationReport {
  status: "VERIFIED" | "HUMAN_REVIEW_REQUIRED" | "FAILED";
  quality_score: number;
  reasons: string[];
  structured_errors: StructuredValidationError[];
  breakdown: QualityScoreBreakdown;
}

export interface EnrichedRecordFlat {
  Part_Desc?: string;
  Mfg_Part_Num?: string;
  Part_Manuf?: string;
  Classpath?: string;
  "Product Name"?: string;
  SHORT_DESC?: string;
  MOBILE_DESC?: string;
  INVOICE_DESC?: string;
  LONG_DESC1?: string;
  MANUFACTURER_NAME?: string;
  MANUFACTURER_CODE?: string;
  BRAND_NAME?: string;
  "Fitting Type"?: string;
  "Connection Size"?: string;
  "Connection Type"?: string;
  Material?: string;
  Angle?: string;
  ENRICHMENT_STATUS?: "VERIFIED" | "HUMAN_REVIEW_REQUIRED" | "FAILED";
  QUALITY_SCORE?: number;
  [key: string]: any;
}

export interface PipelineDetails {
  cleaned: CleanedRowData;
  parsed_hints: ParsedHintsData;
  entity_resolution: EntityResolutionData;
  classification: ClassificationData;
  evidence: EvidenceResult;
  extracted_attributes: Record<string, ExtractedAttributeValue>;
  generated_content: GeneratedContentData;
  validation: ValidationReport;
}

export interface EnrichmentResponse {
  status: string;
  quality_score: number;
  enrichment_status: "VERIFIED" | "HUMAN_REVIEW_REQUIRED" | "FAILED";
  reasons: string[];
  structured_errors: StructuredValidationError[];
  quality_breakdown: QualityScoreBreakdown;
  enriched_record: EnrichedRecordFlat;
  pipeline_details: PipelineDetails;
}

export interface BatchResponse {
  status: string;
  dataset_id?: string;
  dataset_name?: string;
  total_available_rows?: number;
  has_ground_truth?: boolean;
  detected_category?: string;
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
    manufacturer_candidates?: string[];
    brand_candidates?: string[];
  };
}
