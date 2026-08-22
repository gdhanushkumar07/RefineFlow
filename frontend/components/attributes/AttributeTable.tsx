"use client";

import { ExtractedAttributeValue } from "@/lib/types";
import { formatConfidence } from "@/lib/utils";
import { HelpCircle, CheckCircle2 } from "lucide-react";

interface AttributeTableProps {
  attributes: Record<string, ExtractedAttributeValue>;
  onInspectWhy: (key: string, attr: ExtractedAttributeValue) => void;
}

export function AttributeTable({ attributes, onInspectWhy }: AttributeTableProps) {
  const entries = Object.entries(attributes).filter(([_, v]) => v.value);

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
      {entries.map(([key, attr]) => {
        const confText = formatConfidence(attr.confidence);
        return (
          <div
            key={key}
            className="p-4 rounded-xl bg-white/[0.02] border border-border-subtle hover:border-accent-cyan/30 hover:bg-white/[0.04] transition-all flex items-center justify-between gap-4 group"
          >
            <div className="space-y-1">
              <span className="text-[11px] font-bold uppercase tracking-wider text-text-muted block">
                {key}
              </span>
              <div className="text-sm font-bold font-mono text-text-primary">
                {attr.formatted_value || attr.value}
              </div>
            </div>

            <div className="flex flex-col items-end gap-2 shrink-0">
              <div className="flex items-center gap-1.5">
                <span className="text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded-full bg-accent-cyan/10 text-accent-cyan border border-accent-cyan/25">
                  {attr.source}
                </span>
                <span className="text-xs font-mono font-bold text-accent-emerald flex items-center gap-1">
                  <CheckCircle2 className="w-3 h-3" />
                  <span>{confText}</span>
                </span>
              </div>

              <button
                onClick={() => onInspectWhy(key, attr)}
                className="inline-flex items-center gap-1 text-xs font-semibold text-accent-sky hover:text-white bg-accent-sky/10 hover:bg-accent-sky/25 border border-accent-sky/20 px-2.5 py-1 rounded-md transition-all cursor-pointer"
              >
                <HelpCircle className="w-3.5 h-3.5" />
                <span>Why this value?</span>
              </button>
            </div>
          </div>
        );
      })}
    </div>
  );
}
