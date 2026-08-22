"use client";

import { EnrichedRecordFlat } from "@/lib/types";
import { ShieldCheck, Tag, Layers, CheckCircle2 } from "lucide-react";

interface ProductResultCardProps {
  record: EnrichedRecordFlat;
  qualityScore: number;
}

export function ProductResultCard({ record, qualityScore }: ProductResultCardProps) {
  const isVerified = (record.ENRICHMENT_STATUS || "VERIFIED") === "VERIFIED";

  return (
    <div className="p-7 rounded-3xl bg-gradient-to-br from-slate-900/95 via-slate-950/98 to-black border border-sky-400/35 shadow-[0_25px_60px_rgba(0,0,0,0.6)] space-y-6 relative overflow-hidden">
      <div className="absolute top-0 right-0 w-48 h-48 bg-accent-cyan/10 blur-3xl rounded-full pointer-events-none" />

      {/* Header */}
      <div className="flex items-start justify-between relative z-10">
        <div>
          <span className="text-xs font-extrabold uppercase tracking-widest text-accent-cyan block">
            {record.BRAND_NAME || "Resolved Brand"}
          </span>
          <h3 className="text-2xl font-extrabold text-white mt-1 tracking-tight">
            {record.MANUFACTURER_PART_NUMBER || record.Mfg_Part_Num || "MPN"}
          </h3>
        </div>

        <span className="px-3.5 py-1.5 rounded-full text-xs font-extrabold font-mono uppercase bg-accent-emerald/15 text-accent-emerald border border-accent-emerald/35 flex items-center gap-1.5 shadow-[0_0_15px_rgba(16,185,129,0.2)]">
          <ShieldCheck className="w-4 h-4" />
          <span>{isVerified ? "VERIFIED" : "REVIEW"} • {Math.round(qualityScore)}/100</span>
        </span>
      </div>

      {/* Product Title & Spec Summary */}
      <div className="space-y-2 relative z-10">
        <h4 className="text-lg font-bold text-slate-100 leading-snug">
          {record["Product Name"] || record.Part_Desc || "Product Title"}
        </h4>
        <div className="text-xs font-mono text-slate-400 flex items-center gap-1.5">
          <Layers className="w-3.5 h-3.5 text-accent-sky" />
          <span>{record.Classpath || "PLUMBING > FITTINGS"}</span>
        </div>
      </div>

      {/* Key Dimensions Summary */}
      <div className="p-4 rounded-xl bg-white/[0.03] border border-white/10 grid grid-cols-3 gap-3 text-center text-xs relative z-10">
        <div>
          <span className="text-[10px] uppercase text-slate-400 block mb-0.5">Type</span>
          <span className="font-bold text-slate-200 font-mono">{record["Fitting Type"] || "Fitting"}</span>
        </div>
        <div>
          <span className="text-[10px] uppercase text-slate-400 block mb-0.5">Material</span>
          <span className="font-bold text-slate-200 font-mono">{record["Material"] || "Standard"}</span>
        </div>
        <div>
          <span className="text-[10px] uppercase text-slate-400 block mb-0.5">Size</span>
          <span className="font-bold text-slate-200 font-mono">{record["Connection Size"] || "Standard"}</span>
        </div>
      </div>

      {/* Quality Badges */}
      <div className="pt-4 border-t border-white/10 flex flex-wrap gap-2 relative z-10">
        <span className="text-xs font-semibold px-3 py-1 rounded-full bg-white/[0.05] border border-white/10 text-slate-300 flex items-center gap-1.5">
          <CheckCircle2 className="w-3.5 h-3.5 text-accent-emerald" />
          <span>Evidence-Backed</span>
        </span>
        <span className="text-xs font-semibold px-3 py-1 rounded-full bg-white/[0.05] border border-white/10 text-slate-300 flex items-center gap-1.5">
          <CheckCircle2 className="w-3.5 h-3.5 text-accent-emerald" />
          <span>LOV Compliant</span>
        </span>
        <span className="text-xs font-semibold px-3 py-1 rounded-full bg-white/[0.05] border border-white/10 text-slate-300 flex items-center gap-1.5">
          <CheckCircle2 className="w-3.5 h-3.5 text-accent-emerald" />
          <span>Deterministic UOM</span>
        </span>
      </div>
    </div>
  );
}
