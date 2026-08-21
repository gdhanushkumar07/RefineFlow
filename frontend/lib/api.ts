import {
  EnrichmentResponse,
  BatchResponse,
  ReviewQueueResponse,
  PresetItem,
  ProductInputRow,
  HealthResponse,
  MetricsReportData,
} from "./types";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export async function fetchHealth(): Promise<HealthResponse> {
  const res = await fetch(`${API_BASE}/health`, { cache: "no-store" });
  if (!res.ok) throw new Error(`Health check failed: ${res.statusText}`);
  return res.json();
}

export async function fetchPresets(): Promise<PresetItem[]> {
  const res = await fetch(`${API_BASE}/presets`, { cache: "no-store" });
  if (!res.ok) throw new Error(`Presets fetch failed: ${res.statusText}`);
  return res.json();
}

export async function enrichProduct(row: ProductInputRow): Promise<EnrichmentResponse> {
  const res = await fetch(`${API_BASE}/enrich`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(row),
    cache: "no-store",
  });
  if (!res.ok) {
    const errorData = await res.json().catch(() => ({}));
    throw new Error(errorData.detail || `Enrichment failed: ${res.statusText}`);
  }
  return res.json();
}

export async function fetchBatchDataset(maxRows: number = 200): Promise<BatchResponse> {
  const res = await fetch(`${API_BASE}/batch/dataset?max_rows=${maxRows}`, { cache: "no-store" });
  if (!res.ok) throw new Error(`Batch dataset fetch failed: ${res.statusText}`);
  return res.json();
}

export async function fetchReviewQueue(limit: number = 50): Promise<ReviewQueueResponse> {
  const res = await fetch(`${API_BASE}/review-queue?limit=${limit}`, { cache: "no-store" });
  if (!res.ok) throw new Error(`Review queue fetch failed: ${res.statusText}`);
  return res.json();
}

export async function fetchMetrics(): Promise<{ status: string; metrics: MetricsReportData }> {
  const res = await fetch(`${API_BASE}/metrics`, { cache: "no-store" });
  if (!res.ok) throw new Error(`Metrics fetch failed: ${res.statusText}`);
  return res.json();
}

export function getExportCsvUrl(maxRows: number = 200): string {
  return `${API_BASE}/export/csv?max_rows=${maxRows}`;
}
