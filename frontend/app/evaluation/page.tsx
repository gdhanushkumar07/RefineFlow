"use client";

import { useState, useEffect } from "react";
import { fetchBatchDataset } from "@/lib/api";
import { BatchResponse } from "@/lib/types";
import { BatchStatsHero } from "@/components/evaluation/BatchStatsHero";
import { BatchDataTable } from "@/components/evaluation/BatchDataTable";
import { RefreshCw } from "lucide-react";

export default function EvaluationPage() {
  const [data, setData] = useState<BatchResponse | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(true);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    setIsLoading(true);
    try {
      const res = await fetchBatchDataset(200);
      setData(res);
    } catch (err) {
      console.error("Batch dataset fetch failed:", err);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="max-w-6xl mx-auto w-full px-4 sm:px-6 py-10 space-y-8">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div className="space-y-1">
          <span className="text-xs font-bold uppercase tracking-widest text-gold-dark block font-mono">
            EMPIRICAL BENCHMARK PLATFORM
          </span>
          <h1 className="text-3xl sm:text-4xl font-extrabold text-ink-primary tracking-tight">
            200-Item Catalog Evaluation Console
          </h1>
        </div>

        <button
          onClick={loadData}
          disabled={isLoading}
          className="self-start sm:self-auto inline-flex items-center gap-2 px-5 py-2.5 rounded-full text-xs font-semibold text-ink-primary bg-white border border-warm-border hover:bg-cream-surface transition-all cursor-pointer shadow-xs"
        >
          <RefreshCw className={`w-3.5 h-3.5 ${isLoading ? "animate-spin" : ""}`} />
          <span>Refresh Benchmark</span>
        </button>
      </div>

      {data && (
        <>
          <BatchStatsHero data={data} />
          <BatchDataTable records={data.records} />
        </>
      )}

      {isLoading && !data && (
        <div className="p-16 rounded-3xl bg-white border border-warm-border text-center space-y-3 shadow-card">
          <RefreshCw className="w-8 h-8 text-gold animate-spin mx-auto" />
          <p className="text-xs text-ink-muted">Loading 200 catalog evaluation rows...</p>
        </div>
      )}
    </div>
  );
}
