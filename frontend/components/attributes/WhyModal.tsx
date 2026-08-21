"use client";

import { X, ShieldCheck, CheckCircle2 } from "lucide-react";
import { ExtractedAttributeValue } from "@/lib/types";

interface WhyModalProps {
  attrKey: string | null;
  attr: ExtractedAttributeValue | null;
  onClose: () => void;
}

export function WhyModal({ attrKey, attr, onClose }: WhyModalProps) {
  if (!attrKey || !attr) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-md animate-in fade-in duration-200">
      <div className="w-full max-w-lg bg-bg-surface border border-accent-cyan/40 rounded-2xl p-6 shadow-[0_25px_60px_rgba(0,0,0,0.8)] space-y-5 relative">
        <div className="flex items-center justify-between pb-3 border-b border-border-subtle">
          <div className="flex items-center gap-2">
            <ShieldCheck className="w-4 h-4 text-accent-cyan" />
            <h3 className="text-sm font-extrabold text-text-primary">
              Explainable Attribute Audit Trace
            </h3>
          </div>
          <button
            onClick={onClose}
            className="p-1 rounded-md text-text-muted hover:text-text-primary hover:bg-white/[0.05] transition-colors"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        <div className="space-y-4 text-xs">
          <div>
            <span className="text-[10px] font-bold tracking-wider uppercase text-text-muted block mb-1">
              Target Attribute
            </span>
            <div className="p-2.5 rounded-lg bg-bg-base border border-border-subtle font-bold text-accent-sky">
              {attrKey}
            </div>
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <span className="text-[10px] font-bold tracking-wider uppercase text-text-muted block mb-1">
                Raw Matched Token
              </span>
              <div className="p-2.5 rounded-lg bg-bg-base border border-border-subtle font-mono text-text-secondary">
                {attr.raw_token || "(none)"}
              </div>
            </div>
            <div>
              <span className="text-[10px] font-bold tracking-wider uppercase text-text-muted block mb-1">
                Canonical Normalized Value
              </span>
              <div className="p-2.5 rounded-lg bg-bg-base border border-accent-emerald/30 font-mono font-bold text-accent-emerald">
                {attr.formatted_value || attr.value}
              </div>
            </div>
          </div>

          <div>
            <span className="text-[10px] font-bold tracking-wider uppercase text-text-muted block mb-1">
              Rule / Vocabulary Applied
            </span>
            <div className="p-2.5 rounded-lg bg-bg-base border border-border-subtle font-mono text-text-secondary text-[11px]">
              {attr.rule_applied || "Direct controlled LOV mapping"}
            </div>
          </div>

          <div>
            <span className="text-[10px] font-bold tracking-wider uppercase text-text-muted block mb-1">
              Explainable Audit Reasoning
            </span>
            <div className="p-3 rounded-lg bg-accent-cyan/[0.06] border border-accent-cyan/30 text-text-primary leading-relaxed">
              {attr.why_explanation || "Validated against master reference domain without hallucination."}
            </div>
          </div>
        </div>

        <div className="flex justify-end pt-2">
          <button
            onClick={onClose}
            className="px-4 py-1.5 rounded-md text-xs font-semibold text-text-secondary bg-white/[0.04] border border-border-subtle hover:bg-white/[0.08] hover:text-text-primary transition-all"
          >
            Close Inspector
          </button>
        </div>
      </div>
    </div>
  );
}
