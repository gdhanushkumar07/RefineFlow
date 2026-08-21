"use client";

import { ExtractedAttributeValue } from "@/lib/types";
import { formatConfidence } from "@/lib/utils";
import { HelpCircle, CheckCircle2 } from "lucide-react";

interface AttributeInspectorProps {
  attributes: Record<string, ExtractedAttributeValue>;
  onInspectWhy: (key: string, attr: ExtractedAttributeValue) => void;
}

export function AttributeInspector({
  attributes,
  onInspectWhy,
}: AttributeInspectorProps) {
  const entries = Object.entries(attributes).filter(([_, v]) => v.value);

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
      {entries.map(([key, attr]) => {
        const confText = formatConfidence(attr.confidence);
        return (
          <div
            key={key}
            className="p-3.5 rounded-xl bg-white/[0.02] border border-border-subtle hover:border-white/15 hover:bg-white/[0.04] transition-all flex items-center justify-between gap-3 group"
          >
            <div>
              <span className="text-[10px] font-bold uppercase tracking-wider text-text-muted block">
                {key}
              </span>
              <div className="text-sm font-bold font-mono text-text-primary mt-0.5">
                {attr.formatted_value || attr.value}
              </div>
            </div>

            <div className="flex flex-col items-end gap-1.5">
              <div className="flex items-center gap-1.5">
                <span className="text-[10px] font-bold tracking-wider uppercase px-2 py-0.5 rounded-full bg-accent-cyan/10 text-accent-cyan border border-accent-cyan/20">
                  {attr.source}
                </span>
                <span className="text-[10px] font-mono font-bold text-accent-emerald">
                  {confText}
                </span>
              </div>

              <button
                onClick={() => onInspectWhy(key, attr)}
                className="inline-flex items-center gap-1 text-[11px] font-semibold text-accent-sky hover:text-white bg-accent-sky/10 hover:bg-accent-sky/20 px-2 py-0.5 rounded transition-all cursor-pointer"
              >
                <HelpCircle className="w-3 h-3" />
                <span>Why?</span>
              </button>
            </div>
          </div>
        );
      })}
    </div>
  );
}
