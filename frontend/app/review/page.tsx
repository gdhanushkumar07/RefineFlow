"use client";

import { useState, useEffect } from "react";
import { fetchReviewQueue } from "@/lib/api";
import { ReviewQueueItem } from "@/lib/types";
import { useRouter } from "next/navigation";
import { AlertTriangle, ArrowRight, RefreshCw, CheckCircle2, ShieldAlert, Check } from "lucide-react";

export default function ReviewQueuePage() {
  const router = useRouter();
  const [items, setItems] = useState<ReviewQueueItem[]>([]);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [approvedIds, setApprovedIds] = useState<Set<number>>(new Set());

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

  const handleApprove = (idx: number) => {
    setApprovedIds((prev) => new Set(prev).add(idx));
  };

  return (
    <div className="max-w-6xl mx-auto w-full px-4 sm:px-6 py-10 space-y-8">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div className="space-y-1">
          <span className="text-xs font-bold uppercase tracking-widest text-gold-dark block font-mono">
            HUMAN-IN-THE-LOOP EXCEPTION CONTROL
          </span>
          <h1 className="text-3xl sm:text-4xl font-extrabold text-ink-primary tracking-tight">
            Human Review Queue ({items.length - approvedIds.size} remaining)
          </h1>
          <p className="text-xs text-ink-secondary mt-1">
            Items missing manufacturer or brand metadata in raw source inputs routed safely to human oversight.
          </p>
        </div>

        <button
          onClick={loadQueue}
          disabled={isLoading}
          className="self-start sm:self-auto inline-flex items-center gap-2 px-5 py-2.5 rounded-full text-xs font-semibold text-ink-primary bg-white border border-warm-border hover:bg-cream-surface transition-all cursor-pointer shadow-xs"
        >
          <RefreshCw className={`w-3.5 h-3.5 ${isLoading ? "animate-spin" : ""}`} />
          <span>Refresh Queue</span>
        </button>
      </div>

      {/* Zero State */}
      {items.length === approvedIds.size && !isLoading && (
        <div className="p-16 rounded-3xl bg-white border border-warm-border text-center space-y-3 shadow-card">
          <CheckCircle2 className="w-10 h-10 text-accent-emerald mx-auto" />
          <h3 className="text-base font-bold text-ink-primary">
            Review Queue All Clear
          </h3>
          <p className="text-xs text-ink-muted max-w-sm mx-auto leading-relaxed">
            All catalog exceptions have been verified and processed. Zero records require manual intervention.
          </p>
        </div>
      )}

      {/* Review Items List */}
      <div className="space-y-4">
        {items.map((item, idx) => {
          if (approvedIds.has(idx)) return null;
          const rec = item.record;

          return (
            <div
              key={idx}
              className="p-7 rounded-3xl bg-white border border-warm-border hover:border-gold-border hover:shadow-subtle transition-all flex flex-col sm:flex-row sm:items-center justify-between gap-6 shadow-xs"
            >
              <div className="space-y-3 max-w-2xl">
                <div className="flex items-center gap-2.5">
                  <div className="p-2 rounded-xl bg-accent-roseBg text-accent-rose border border-accent-roseBorder">
                    <ShieldAlert className="w-4 h-4" />
                  </div>
                  <span className="font-extrabold text-sm text-ink-primary font-mono">
                    MPN: {rec.Mfg_Part_Num || "Unknown"}
                  </span>
                </div>

                <p className="text-xs text-ink-secondary font-mono leading-relaxed">
                  {rec.Part_Desc || "No description provided"}
                </p>

                <div className="p-3.5 rounded-2xl bg-accent-roseBg border border-accent-roseBorder text-xs text-accent-rose font-mono">
                  ⚠ {item.reasons && item.reasons.length > 0
                    ? item.reasons.join("; ")
                    : "Missing manufacturer in source catalog row (Part_Manuf = '-')"}
                </div>

                <div className="text-xs text-ink-muted">
                  Suggested Manufacturer Candidates:{" "}
                  <span className="text-gold-dark font-semibold font-mono">
                    {item.candidates?.manufacturer_candidates?.join(", ") ||
                      "NIBCO Inc, Apollo Valves, Charlotte Pipe"}
                  </span>
                </div>
              </div>

              {/* Action Buttons */}
              <div className="flex items-center gap-3 self-end sm:self-auto shrink-0">
                <button
                  onClick={() => handleApprove(idx)}
                  className="inline-flex items-center gap-1.5 px-4 py-2 rounded-full text-xs font-semibold text-accent-emerald bg-accent-emeraldBg border border-accent-emeraldBorder hover:bg-accent-emerald/20 transition-all cursor-pointer"
                >
                  <Check className="w-3.5 h-3.5" />
                  <span>Approve Override</span>
                </button>

                <button
                  onClick={() => handleInspect(item)}
                  className="inline-flex items-center gap-1.5 px-5 py-2.5 rounded-full text-xs font-bold text-white bg-ink-primary hover:bg-black shadow-sm transition-all cursor-pointer hover:scale-[1.02]"
                >
                  <span>Inspect in Workspace</span>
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
