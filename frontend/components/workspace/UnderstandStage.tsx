"use client";

import { EnrichmentResponse, ExtractedAttributeValue } from "@/lib/types";
import { AttributeInspector } from "@/components/attributes/AttributeInspector";
import { ShieldCheck, Tag } from "lucide-react";

interface UnderstandStageProps {
  data: EnrichmentResponse;
  onInspectWhy: (key: string, attr: ExtractedAttributeValue) => void;
}

export function UnderstandStage({ data, onInspectWhy }: UnderstandStageProps) {
  const rec = data.enriched_record;
  const det = data.pipeline_details;

  return (
    <div className="space-y-6">
      {/* Product Identity Banner */}
      <div className="p-5 rounded-2xl bg-accent-cyan/[0.04] border border-accent-cyan/25 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <div className="text-xs font-bold uppercase tracking-wider text-accent-cyan flex items-center gap-1.5">
            <Tag className="w-3.5 h-3.5" />
            <span>{rec.BRAND_NAME || "Resolved Brand"}</span>
          </div>
          <h2 className="text-xl sm:text-2xl font-extrabold text-text-primary mt-1">
            {rec.MANUFACTURER_NAME || "Manufacturer"} • {rec.MANUFACTURER_PART_NUMBER || "MPN"}
          </h2>
          <div className="text-xs font-mono text-text-secondary mt-1">
            {rec.Classpath || "PLUMBING > FITTINGS"}
          </div>
        </div>

        <div className="flex items-center gap-2 self-start sm:self-auto">
          <span className="px-3 py-1 rounded-full text-xs font-bold tracking-wide uppercase bg-accent-emerald/10 text-accent-emerald border border-accent-emerald/30 flex items-center gap-1.5">
            <ShieldCheck className="w-3.5 h-3.5" />
            <span>5-Tier Resolved</span>
          </span>
        </div>
      </div>

      {/* Extracted Facts & Attribute Inspector */}
      <div className="space-y-3">
        <div className="flex items-center justify-between">
          <h3 className="text-xs font-bold uppercase tracking-wider text-text-muted">
            Extracted LOV-Controlled Attributes
          </h3>
          <span className="text-xs text-text-secondary">
            Click &apos;Why?&apos; on any row to view explainable audit reasoning
          </span>
        </div>

        <AttributeInspector
          attributes={det.extracted_attributes}
          onInspectWhy={onInspectWhy}
        />
      </div>
    </div>
  );
}
