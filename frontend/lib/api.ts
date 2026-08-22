import {
  EnrichmentResponse,
  BatchResponse,
  ProductInputRow,
  PresetItem,
  ReviewQueueItem,
  DatasetMetadata,
  DatasetPreviewResponse,
  ReferenceItem,
  ColumnMapping,
} from "./types";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export async function fetchHealth(): Promise<any> {
  const res = await fetch(`${API_BASE}/health`, { cache: "no-store" });
  if (!res.ok) throw new Error("Health check failed");
  return res.json();
}

export async function fetchDatasets(): Promise<{ active_dataset_id: string; datasets: DatasetMetadata[] }> {
  const res = await fetch(`${API_BASE}/datasets`, { cache: "no-store" });
  if (!res.ok) throw new Error("Failed to fetch datasets");
  return res.json();
}

export async function fetchDataset(datasetId: string): Promise<DatasetMetadata> {
  const res = await fetch(`${API_BASE}/datasets/${datasetId}`, { cache: "no-store" });
  if (!res.ok) throw new Error(`Failed to fetch dataset ${datasetId}`);
  return res.json();
}

export async function fetchDatasetPreview(datasetId: string, limit: number = 5): Promise<DatasetPreviewResponse> {
  const res = await fetch(`${API_BASE}/datasets/${datasetId}/preview?limit=${limit}`, { cache: "no-store" });
  if (!res.ok) throw new Error(`Failed to preview dataset ${datasetId}`);
  return res.json();
}

export async function updateDatasetMapping(datasetId: string, mapping: ColumnMapping): Promise<any> {
  const res = await fetch(`${API_BASE}/datasets/${datasetId}/mapping`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(mapping),
  });
  if (!res.ok) throw new Error("Failed to update column mapping");
  return res.json();
}

export async function uploadDatasetFile(formData: FormData): Promise<{ status: string; message: string; dataset: DatasetMetadata }> {
  const res = await fetch(`${API_BASE}/datasets/upload`, {
    method: "POST",
    body: formData,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: "Upload failed" }));
    throw new Error(err.detail || "Upload failed");
  }
  return res.json();
}

export async function fetchReferences(): Promise<{ status: string; references: ReferenceItem[] }> {
  const res = await fetch(`${API_BASE}/references`, { cache: "no-store" });
  if (!res.ok) throw new Error("Failed to fetch references");
  return res.json();
}

export async function fetchPresets(): Promise<PresetItem[]> {
  const res = await fetch(`${API_BASE}/presets`, { cache: "no-store" });
  if (!res.ok) throw new Error("Failed to fetch presets");
  return res.json();
}

export async function enrichProduct(row: ProductInputRow): Promise<EnrichmentResponse> {
  const res = await fetch(`${API_BASE}/enrich`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(row),
  });
  if (!res.ok) throw new Error("Product enrichment failed");
  return res.json();
}

export async function fetchBatchDataset(
  maxRows?: number,
  datasetId: string = "sample_200",
  offset: number = 0
): Promise<BatchResponse> {
  let url = `${API_BASE}/batch/dataset?dataset_id=${encodeURIComponent(datasetId)}&offset=${offset}`;
  if (maxRows) {
    url += `&max_rows=${maxRows}`;
  }
  const res = await fetch(url, { cache: "no-store" });
  if (!res.ok) throw new Error("Failed to fetch batch dataset");
  return res.json();
}

export async function fetchReviewQueue(limit: number = 50): Promise<{ queue_count: number; items: ReviewQueueItem[] }> {
  const res = await fetch(`${API_BASE}/review-queue?limit=${limit}`, { cache: "no-store" });
  if (!res.ok) throw new Error("Failed to fetch review queue");
  return res.json();
}

export async function fetchMetrics(datasetId: string = "sample_200", maxRows?: number): Promise<any> {
  let url = `${API_BASE}/metrics?dataset_id=${encodeURIComponent(datasetId)}`;
  if (maxRows) {
    url += `&max_rows=${maxRows}`;
  }
  const res = await fetch(url, { cache: "no-store" });
  if (!res.ok) throw new Error("Failed to fetch metrics");
  return res.json();
}

export function getExportCsvUrl(datasetId: string = "sample_200", maxRows?: number): string {
  let url = `${API_BASE}/export/csv?dataset_id=${encodeURIComponent(datasetId)}`;
  if (maxRows) {
    url += `&max_rows=${maxRows}`;
  }
  return url;
}
