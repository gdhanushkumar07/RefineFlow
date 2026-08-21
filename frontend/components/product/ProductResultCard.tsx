"use client";

import { EnrichedRecordFlat } from "@/lib/types";
import { ShieldCheck, Tag } from "lucide-react";

interface ProductResultCardProps {
  record: EnrichedRecordFlat;
  qualityScore: number;
}

export function ProductResultCard({ record, qualityScore }: ProductResultCardProps) {
  return (
    <div className="p-6 rounded-2xl bg-gradient-to-br from-slate-900/90 to-slate-950/95 border border-sky-400/30 shadow-[0_20px_50px_rgba(0,0,0,0.5)] space-y-5">
      <div className="flex items-start justify-between">
        <div>
          <span className="text-[11px] font-extrabold uppercase tracking-widest text-accent-cyan block">
            {record.BRAND_NAME || "Resolved Brand"}
          </span>
          <h3 className="text-xl font-extrabold text-white mt-0.5">
            {record.MANUFACTURER_PART_NUMBER || record.Mfg_Part_Num || "MPN"}
          </h3>
        </div>

        <span className="px-3 py-1 rounded-full text-xs font-bold font-mono uppercase bg-accent-emerald/15 text-accent-emerald border border-accent-emerald/30 flex items-center gap-1.5">
          <ShieldCheck className="w-3.5 h-3.5" />
          <span>VERIFIED • {Math.round(qualityScore)}/100</span>
        </span>
      </div>

      <div>
        <div className="text-base font-bold text-slate-100">
          {record["Product Name"] || record.Part_Desc || "Product Title"}
        </div>
        <div className="text-xs font-mono text-slate-400 mt-1">
          {record.Classpath || "PLUMBING > FITTINGS"}
        </div>
      </div>

      <div className="pt-4 border-t border-white/10 flex flex-wrap gap-2">
        <span className="text-[10px] font-semibold px-2.5 py-1 rounded-full bg-white/[0.04] border border-white/10 text-slate-300">
          Evidence-Backed
        </span>
        <span className="text-[10px] font-semibold px-2.5 py-1 rounded-full bg-white/[0.04] border border-white/10 text-slate-300">
          LOV Compliant
        </span>
        <span className="text-[10px] font-semibold px-2.5 py-1 rounded-full bg-white/[0.04] border border-white/10 text-slate-300">
          Deterministic UOM
        </span>
      </div>
    </div>
  );
}
