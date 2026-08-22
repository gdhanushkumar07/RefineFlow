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
            className="p-5 rounded-2xl bg-white border border-warm-border hover:border-gold-border hover:shadow-subtle transition-all flex items-center justify-between gap-4 group"
          >
            <div className="space-y-1">
              <span className="text-[11px] font-bold uppercase tracking-wider text-ink-muted block">
                {key}
              </span>
              <div className="text-sm font-bold font-mono text-ink-primary">
                {attr.formatted_value || attr.value}
              </div>
            </div>

            <div className="flex flex-col items-end gap-2 shrink-0">
              <div className="flex items-center gap-1.5">
                <span className="text-[10px] font-bold uppercase tracking-wider px-2.5 py-0.5 rounded-full bg-cream-muted text-ink-secondary border border-warm-subtle">
                  {attr.source}
                </span>
                <span className="text-xs font-mono font-bold text-accent-emerald flex items-center gap-1">
                  <CheckCircle2 className="w-3.5 h-3.5 text-accent-emerald" />
                  <span>{confText}</span>
                </span>
              </div>

              <button
                onClick={() => onInspectWhy(key, attr)}
                className="inline-flex items-center gap-1.5 text-xs font-semibold text-gold-dark hover:text-ink-primary bg-gold-soft hover:bg-gold/15 border border-gold-border px-3 py-1 rounded-full transition-all cursor-pointer"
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
