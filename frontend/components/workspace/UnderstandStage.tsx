"use client";

import { EnrichmentResponse, ExtractedAttributeValue } from "@/lib/types";
import { AttributeTable } from "@/components/attributes/AttributeTable";
import { ShieldCheck, Tag, Cpu, Layers } from "lucide-react";

interface UnderstandStageProps {
  data: EnrichmentResponse;
  onInspectWhy: (key: string, attr: ExtractedAttributeValue) => void;
}

export function UnderstandStage({ data, onInspectWhy }: UnderstandStageProps) {
  const rec = data.enriched_record;
  const det = data.pipeline_details;

  return (
    <div className="space-y-8">
      {/* Product Identity Banner */}
      <div className="p-6 sm:p-8 rounded-2xl bg-accent-cyan/[0.04] border border-accent-cyan/25 flex flex-col sm:flex-row sm:items-center justify-between gap-6">
        <div className="space-y-2">
          <div className="text-xs font-bold uppercase tracking-wider text-accent-cyan flex items-center gap-2">
            <Tag className="w-4 h-4" />
            <span>{rec.BRAND_NAME || "Resolved Brand"}</span>
          </div>
          <h2 className="text-2xl sm:text-3xl font-extrabold text-text-primary tracking-tight">
            {rec.MANUFACTURER_NAME || "Manufacturer"} • {rec.MANUFACTURER_PART_NUMBER || "MPN"}
          </h2>
          <div className="text-xs font-mono text-text-secondary flex items-center gap-2">
            <Layers className="w-3.5 h-3.5 text-accent-sky shrink-0" />
            <span>{rec.Classpath || "PLUMBING > FITTINGS"}</span>
          </div>
        </div>

        <div className="flex items-center gap-2 self-start sm:self-auto">
          <span className="px-4 py-2 rounded-xl text-xs font-bold tracking-wide uppercase bg-accent-emerald/10 text-accent-emerald border border-accent-emerald/30 flex items-center gap-2 shadow-[0_0_15px_rgba(16,185,129,0.15)]">
            <ShieldCheck className="w-4 h-4" />
            <span>5-Tier Entity Resolved</span>
          </span>
        </div>
      </div>

      {/* Extracted Facts & Attribute Table */}
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-xs font-bold uppercase tracking-wider text-text-primary">
              Extracted Controlled Attributes ({Object.keys(det.extracted_attributes || {}).length})
            </h3>
            <p className="text-xs text-text-muted mt-0.5">
              Click &quot;Why this value?&quot; on any row to open the explainable audit trace.
            </p>
          </div>
        </div>

        <AttributeTable
          attributes={det.extracted_attributes}
          onInspectWhy={onInspectWhy}
        />
      </div>
    </div>
  );
}
