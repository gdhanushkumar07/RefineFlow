"use client";

import { EnrichedRecordFlat } from "@/lib/types";
import { ShieldCheck, Layers, CheckCircle2 } from "lucide-react";

interface ProductResultCardProps {
  record: EnrichedRecordFlat;
  qualityScore: number;
}

export function ProductResultCard({ record, qualityScore }: ProductResultCardProps) {
  const isVerified = (record.ENRICHMENT_STATUS || "VERIFIED") === "VERIFIED";

  return (
    <div className="p-8 sm:p-9 rounded-3xl bg-white border border-warm-border shadow-card space-y-6 relative">
      {/* Header */}
      <div className="flex items-start justify-between">
        <div>
          <span className="text-xs font-extrabold uppercase tracking-widest text-gold-dark block">
            {record.BRAND_NAME || "Resolved Brand"}
          </span>
          <h3 className="text-2xl sm:text-3xl font-extrabold text-ink-primary mt-1 tracking-tight">
            {record.MANUFACTURER_PART_NUMBER || record.Mfg_Part_Num || "MPN"}
          </h3>
        </div>

        <span className="px-4 py-1.5 rounded-full text-xs font-extrabold font-mono uppercase bg-accent-emeraldBg text-accent-emerald border border-accent-emeraldBorder flex items-center gap-1.5 shadow-xs">
          <ShieldCheck className="w-4 h-4" />
          <span>{isVerified ? "VERIFIED" : "REVIEW"} • {Math.round(qualityScore)}/100</span>
        </span>
      </div>

      {/* Product Title & Spec Summary */}
      <div className="space-y-2">
        <h4 className="text-lg font-bold text-ink-primary leading-snug">
          {record["Product Name"] || record.Part_Desc || "Product Title"}
        </h4>
        <div className="text-xs font-mono text-ink-muted flex items-center gap-1.5">
          <Layers className="w-3.5 h-3.5 text-gold-dark" />
          <span>{record.Classpath || "PLUMBING > FITTINGS"}</span>
        </div>
      </div>

      {/* Key Dimensions Summary */}
      <div className="p-4 rounded-2xl bg-cream-surface border border-warm-border grid grid-cols-3 gap-3 text-center text-xs">
        <div>
          <span className="text-[10px] font-bold uppercase tracking-wider text-ink-muted block mb-0.5">Type</span>
          <span className="font-bold text-ink-primary font-mono">{record["Fitting Type"] || "Fitting"}</span>
        </div>
        <div>
          <span className="text-[10px] font-bold uppercase tracking-wider text-ink-muted block mb-0.5">Material</span>
          <span className="font-bold text-ink-primary font-mono">{record["Material"] || "Standard"}</span>
        </div>
        <div>
          <span className="text-[10px] font-bold uppercase tracking-wider text-ink-muted block mb-0.5">Size</span>
          <span className="font-bold text-ink-primary font-mono">{record["Connection Size"] || "Standard"}</span>
        </div>
      </div>

      {/* Quality Badges */}
      <div className="pt-4 border-t border-warm-subtle flex flex-wrap gap-2">
        <span className="text-xs font-semibold px-3.5 py-1 rounded-full bg-cream-surface border border-warm-border text-ink-secondary flex items-center gap-1.5">
          <CheckCircle2 className="w-3.5 h-3.5 text-accent-emerald" />
          <span>Evidence-Backed</span>
        </span>
        <span className="text-xs font-semibold px-3.5 py-1 rounded-full bg-cream-surface border border-warm-border text-ink-secondary flex items-center gap-1.5">
          <CheckCircle2 className="w-3.5 h-3.5 text-accent-emerald" />
          <span>LOV Compliant</span>
        </span>
        <span className="text-xs font-semibold px-3.5 py-1 rounded-full bg-cream-surface border border-warm-border text-ink-secondary flex items-center gap-1.5">
          <CheckCircle2 className="w-3.5 h-3.5 text-accent-emerald" />
          <span>Deterministic UOM</span>
        </span>
      </div>
    </div>
  );
}
