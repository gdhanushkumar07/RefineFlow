"use client";

import { useState, useEffect, Suspense } from "react";
import { useSearchParams, useRouter } from "next/navigation";
import { fetchBatchDataset, fetchDatasets, getExportCsvUrl } from "@/lib/api";
import { BatchResponse, DatasetMetadata } from "@/lib/types";
import { BatchStatsHero } from "@/components/evaluation/BatchStatsHero";
import { BatchDataTable } from "@/components/evaluation/BatchDataTable";
import { RefreshCw, Database, Download, Layers, CheckCircle2, AlertCircle } from "lucide-react";

function EvaluationContent() {
  const searchParams = useSearchParams();
  const router = useRouter();
  const initialDatasetId = searchParams.get("dataset_id") || "sample_200";

  const [datasets, setDatasets] = useState<DatasetMetadata[]>([]);
  const [selectedDatasetId, setSelectedDatasetId] = useState<string>(initialDatasetId);
  const [data, setData] = useState<BatchResponse | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(true);

  useEffect(() => {
    fetchDatasets()
      .then((res) => {
        setDatasets(res.datasets);
      })
      .catch((err) => console.error("Datasets fetch failed:", err));
  }, []);

  useEffect(() => {
    loadData(selectedDatasetId);
  }, [selectedDatasetId]);

  const loadData = async (datasetId: string) => {
    setIsLoading(true);
    try {
      const res = await fetchBatchDataset(undefined, datasetId);
      setData(res);
    } catch (err) {
      console.error("Batch dataset fetch failed:", err);
    } finally {
      setIsLoading(false);
    }
  };

  const handleDatasetChange = (id: string) => {
    setSelectedDatasetId(id);
    router.push(`/evaluation?dataset_id=${encodeURIComponent(id)}`);
  };

  const currentMeta = datasets.find((d) => d.id === selectedDatasetId);

  return (
    <div className="max-w-6xl mx-auto w-full px-4 sm:px-6 py-10 space-y-8">
      {/* Header with Dataset Selector */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 pb-4 border-b border-warm-subtle">
        <div className="space-y-1">
          <span className="text-xs font-bold uppercase tracking-widest text-gold-dark block font-mono">
            DYNAMIC CATALOG BENCHMARK PLATFORM
          </span>
          <h1 className="text-3xl sm:text-4xl font-extrabold text-ink-primary tracking-tight">
            Catalog Evaluation Console
          </h1>
          <p className="text-xs text-ink-secondary mt-1">
            Empirical compliance, LOV conformance, and quality scoring across arbitrary product catalogs.
          </p>
        </div>

        {/* Dataset Switcher Dropdown */}
        <div className="flex items-center gap-3 self-start md:self-auto">
          <div className="flex items-center gap-2 bg-white border border-warm-border rounded-full px-4 py-2 shadow-xs">
            <Database className="w-4 h-4 text-gold-dark shrink-0" />
            <select
              value={selectedDatasetId}
              onChange={(e) => handleDatasetChange(e.target.value)}
              className="bg-transparent text-xs font-bold text-ink-primary focus:outline-none cursor-pointer"
            >
              {datasets.map((d) => (
                <option key={d.id} value={d.id}>
                  {d.name} ({d.total_rows.toLocaleString()} items)
                </option>
              ))}
            </select>
          </div>

          <button
            onClick={() => loadData(selectedDatasetId)}
            disabled={isLoading}
            className="inline-flex items-center gap-2 px-4 py-2 rounded-full text-xs font-semibold text-ink-primary bg-white border border-warm-border hover:bg-cream-surface transition-all cursor-pointer shadow-xs"
            title="Re-run batch evaluation"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${isLoading ? "animate-spin" : ""}`} />
            <span className="hidden sm:inline">Refresh</span>
          </button>
        </div>
      </div>

      {/* Dataset Context Bar */}
      {currentMeta && (
        <div className="p-4 rounded-2xl bg-white border border-warm-border flex flex-wrap items-center justify-between gap-4 shadow-xs text-xs font-mono">
          <div className="flex flex-wrap items-center gap-3">
            <span className="px-3 py-1 rounded-full bg-cream-muted font-bold text-ink-primary">
              {currentMeta.name}
            </span>
            <span className="text-ink-secondary">
              Total: <strong className="text-ink-primary">{currentMeta.total_rows.toLocaleString()} products</strong>
            </span>
            <span className="text-ink-secondary">
              Format: <strong className="text-ink-primary">{currentMeta.file_format}</strong>
            </span>
            <span className="text-ink-secondary">
              Category: <strong className="text-gold-dark">{currentMeta.detected_category}</strong>
            </span>
          </div>

          <div className="flex items-center gap-3">
            <span
              className={`px-3 py-1 rounded-full text-[11px] font-bold uppercase ${
                currentMeta.has_ground_truth
                  ? "bg-accent-emeraldBg text-accent-emerald border border-accent-emeraldBorder"
                  : "bg-gold-soft text-gold-dark border border-gold-border"
              }`}
            >
              {currentMeta.has_ground_truth
                ? "Ground Truth Available (Accuracy + Quality)"
                : "Ground Truth Not Provided (Quality / Validation Mode)"}
            </span>

            <a
              href={getExportCsvUrl(selectedDatasetId)}
              target="_blank"
              rel="noreferrer"
              className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-bold text-white bg-ink-primary hover:bg-black transition-all shadow-xs"
            >
              <Download className="w-3 h-3" />
              <span>Export Enriched CSV</span>
            </a>
          </div>
        </div>
      )}

      {/* Batch Metrics & Data Stream */}
      {data && (
        <>
          <BatchStatsHero data={data} />
          <BatchDataTable records={data.records} />
        </>
      )}

      {isLoading && !data && (
        <div className="p-16 rounded-3xl bg-white border border-warm-border text-center space-y-3 shadow-card">
          <RefreshCw className="w-8 h-8 text-gold animate-spin mx-auto" />
          <p className="text-xs text-ink-muted">Processing catalog evaluation stream...</p>
        </div>
      )}
    </div>
  );
}

export default function EvaluationPage() {
  return (
    <Suspense
      fallback={
        <div className="p-16 text-center text-xs text-ink-muted">
          <RefreshCw className="w-8 h-8 text-gold animate-spin mx-auto mb-3" />
          <span>Loading Evaluation Console...</span>
        </div>
      }
    >
      <EvaluationContent />
    </Suspense>
  );
}
