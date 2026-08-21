"use client";

import { useState, useEffect } from "react";
import { fetchBatchDataset } from "@/lib/api";
import { BatchResponse } from "@/lib/types";
import { BatchStatsHero } from "@/components/evaluation/BatchStatsHero";
import { BatchDataTable } from "@/components/evaluation/BatchDataTable";
import { BarChart3, RefreshCw } from "lucide-react";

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
    <div className="max-w-6xl mx-auto w-full px-4 sm:px-6 py-8 space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div className="space-y-1">
          <span className="text-xs font-bold uppercase tracking-widest text-accent-cyan block">
            Empirical Benchmark Platform
          </span>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-text-primary tracking-tight">
            200-Item Catalog Evaluation Console
          </h1>
        </div>

        <button
          onClick={loadData}
          disabled={isLoading}
          className="self-start sm:self-auto inline-flex items-center gap-2 px-4 py-2 rounded-lg text-xs font-semibold text-text-secondary hover:text-text-primary bg-white/[0.04] border border-border-subtle hover:bg-white/[0.08] transition-all cursor-pointer"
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
        <div className="p-12 rounded-2xl bg-bg-surface/50 border border-border-subtle text-center space-y-3">
          <RefreshCw className="w-6 h-6 text-accent-cyan animate-spin mx-auto" />
          <p className="text-xs text-text-muted">Loading 200 catalog evaluation rows...</p>
        </div>
      )}
    </div>
  );
}
