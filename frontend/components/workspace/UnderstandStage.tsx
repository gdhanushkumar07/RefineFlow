"use client";

import { EnrichmentResponse, ExtractedAttributeValue } from "@/lib/types";
import { AttributeTable } from "@/components/attributes/AttributeTable";
import { ShieldCheck, Tag, Layers } from "lucide-react";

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
      <div className="p-7 sm:p-9 rounded-3xl bg-cream-surface border border-warm-border flex flex-col sm:flex-row sm:items-center justify-between gap-6 shadow-subtle">
        <div className="space-y-2">
          <div className="text-xs font-bold uppercase tracking-widest text-gold-dark flex items-center gap-2">
            <Tag className="w-4 h-4" />
            <span>{rec.BRAND_NAME || "Resolved Brand"}</span>
          </div>
          <h2 className="text-2xl sm:text-3xl font-extrabold text-ink-primary tracking-tight">
            {rec.MANUFACTURER_NAME || "Manufacturer"} • {rec.MANUFACTURER_PART_NUMBER || "MPN"}
          </h2>
          <div className="text-xs font-mono text-ink-secondary flex items-center gap-2">
            <Layers className="w-3.5 h-3.5 text-gold-dark shrink-0" />
            <span>{rec.Classpath || "PLUMBING > FITTINGS"}</span>
          </div>
        </div>

        <div className="flex items-center gap-2 self-start sm:self-auto">
          <span className="px-4 py-2 rounded-full text-xs font-bold tracking-wide uppercase bg-accent-emeraldBg text-accent-emerald border border-accent-emeraldBorder flex items-center gap-2 shadow-xs">
            <ShieldCheck className="w-4 h-4" />
            <span>5-Tier Entity Resolved</span>
          </span>
        </div>
      </div>

      {/* Extracted Facts & Attribute Table */}
      <div className="space-y-4">
        <div>
          <span className="text-[10px] font-bold font-mono tracking-widest uppercase text-gold-dark block">
            CONTROLLED EXTRACTION
          </span>
          <h3 className="text-sm font-bold uppercase tracking-wider text-ink-primary">
            Extracted Product Attributes ({Object.keys(det.extracted_attributes || {}).length})
          </h3>
          <p className="text-xs text-ink-muted mt-0.5">
            Click &quot;Why this value?&quot; on any row to open the explainable audit trace.
          </p>
        </div>

        <AttributeTable
          attributes={det.extracted_attributes}
          onInspectWhy={onInspectWhy}
        />
      </div>
    </div>
  );
}
