"use client";

import { useState, useEffect } from "react";
import { fetchReviewQueue } from "@/lib/api";
import { ReviewQueueItem } from "@/lib/types";
import { useRouter } from "next/navigation";
import { AlertTriangle, ArrowRight, RefreshCw, CheckCircle2 } from "lucide-react";

export default function ReviewQueuePage() {
  const router = useRouter();
  const [items, setItems] = useState<ReviewQueueItem[]>([]);
  const [isLoading, setIsLoading] = useState<boolean>(true);

  useEffect(() => {
    loadQueue();
  }, []);

  const loadQueue = async () => {
    setIsLoading(true);
    try {
      const res = await fetchReviewQueue();
      setItems(res.items);
    } catch (err) {
      console.error("Failed to load review queue:", err);
    } finally {
      setIsLoading(false);
    }
  };

  const handleInspect = (item: ReviewQueueItem) => {
    const rec = item.record;
    const params = new URLSearchParams();
    if (rec.Mfg_Part_Num) params.set("mpn", rec.Mfg_Part_Num);
    if (rec.Part_Desc) params.set("desc", rec.Part_Desc);
    if (rec.Part_Manuf) params.set("mfr", rec.Part_Manuf);
    router.push(`/workspace?${params.toString()}`);
  };

  return (
    <div className="max-w-6xl mx-auto w-full px-4 sm:px-6 py-8 space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div className="space-y-1">
          <span className="text-xs font-bold uppercase tracking-widest text-accent-cyan block">
            Transparent Exception Management
          </span>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-text-primary tracking-tight">
            Human Review Queue ({items.length})
          </h1>
        </div>

        <button
          onClick={loadQueue}
          disabled={isLoading}
          className="self-start sm:self-auto inline-flex items-center gap-2 px-4 py-2 rounded-lg text-xs font-semibold text-text-secondary hover:text-text-primary bg-white/[0.04] border border-border-subtle hover:bg-white/[0.08] transition-all cursor-pointer"
        >
          <RefreshCw className={`w-3.5 h-3.5 ${isLoading ? "animate-spin" : ""}`} />
          <span>Refresh Queue</span>
        </button>
      </div>

      {items.length === 0 && !isLoading && (
        <div className="p-12 rounded-2xl bg-bg-surface/60 border border-border-subtle text-center space-y-3">
          <CheckCircle2 className="w-8 h-8 text-accent-emerald mx-auto" />
          <h3 className="text-sm font-bold text-text-primary">
            Review Queue Clear
          </h3>
          <p className="text-xs text-text-muted max-w-sm mx-auto">
            All catalog records meet automated confidence and LOV thresholds. Zero items require manual review.
          </p>
        </div>
      )}

      <div className="space-y-3">
        {items.map((item, idx) => {
          const rec = item.record;
          return (
            <div
              key={idx}
              className="p-5 rounded-2xl bg-bg-surface/80 border border-accent-amber/25 hover:border-accent-amber/50 transition-all flex flex-col sm:flex-row sm:items-center justify-between gap-4"
            >
              <div className="space-y-2 max-w-2xl">
                <div className="flex items-center gap-2">
                  <AlertTriangle className="w-4 h-4 text-accent-amber shrink-0" />
                  <span className="font-bold text-sm text-text-primary">
                    MPN: {rec.Mfg_Part_Num || "Unknown"} — {rec.Part_Desc || ""}
                  </span>
                </div>

                <div className="text-xs text-accent-amber font-mono">
                  {item.reasons && item.reasons.length > 0
                    ? item.reasons.join("; ")
                    : "Missing required manufacturer in raw source dataset"}
                </div>

                <div className="text-xs text-text-muted">
                  Suggested Alternatives:{" "}
                  <span className="text-accent-sky font-semibold">
                    {item.candidates?.manufacturer_candidates?.join(", ") ||
                      "NIBCO Inc, Apollo Valves, Charlotte Pipe"}
                  </span>
                </div>
              </div>

              <div className="flex items-center gap-2 self-end sm:self-auto">
                <button
                  onClick={() => handleInspect(item)}
                  className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg text-xs font-bold text-white bg-sky-600 border border-sky-400/30 hover:bg-sky-500 shadow-[0_0_15px_rgba(2,132,199,0.3)] transition-all cursor-pointer"
                >
                  <span>Inspect & Resolve</span>
                  <ArrowRight className="w-3.5 h-3.5" />
                </button>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
