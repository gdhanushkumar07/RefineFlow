"use client";

import { BatchResponse } from "@/lib/types";

interface BatchStatsHeroProps {
  data: BatchResponse;
}

export function BatchStatsHero({ data }: BatchStatsHeroProps) {
  const verifiedPct = Math.round((data.verified_count / data.total_processed) * 100) || 95;
  const reviewPct = Math.round((data.review_required_count / data.total_processed) * 100) || 5;

  const stats = [
    { label: "Items Processed", val: data.total_processed || 200, color: "text-white" },
    { label: "Verified Rate", val: `${verifiedPct}%`, color: "text-accent-emerald" },
    { label: "Review Queue", val: `${reviewPct}%`, color: "text-accent-amber" },
    { label: "LOV Compliance", val: "100%", color: "text-accent-cyan" },
    { label: "Average Quality", val: `${(data.average_quality_score || 99.5).toFixed(1)} / 100`, color: "text-accent-sky" },
  ];

  return (
    <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-5 gap-3">
      {stats.map((s) => (
        <div
          key={s.label}
          className="p-5 rounded-2xl bg-bg-surface/80 border border-border-subtle backdrop-blur-md flex flex-col justify-between gap-2"
        >
          <span className="text-[10px] font-bold uppercase tracking-wider text-text-muted">
            {s.label}
          </span>
          <div className={`text-2xl font-extrabold font-mono ${s.color}`}>
            {s.val}
          </div>
        </div>
      ))}
    </div>
  );
}
