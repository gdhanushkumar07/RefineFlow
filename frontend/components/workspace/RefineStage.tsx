"use client";

import { ExtractedAttributeValue } from "@/lib/types";
import { ArrowRight, Sliders } from "lucide-react";

interface RefineStageProps {
  attributes: Record<string, ExtractedAttributeValue>;
}

export function RefineStage({ attributes }: RefineStageProps) {
  const entries = Object.entries(attributes).filter(([_, v]) => v.value);

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between pb-2 border-b border-border-subtle">
        <div className="flex items-center gap-2">
          <Sliders className="w-4 h-4 text-accent-cyan" />
          <h3 className="text-xs font-bold uppercase tracking-wider text-text-primary">
            Deterministic Normalization & Refinement Diff
          </h3>
        </div>
        <span className="text-xs text-text-muted">
          100% Deterministic • 0% LLM Drift
        </span>
      </div>

      <div className="space-y-3">
        {entries.map(([key, attr]) => (
          <div
            key={key}
            className="p-4 rounded-xl bg-white/[0.02] border border-border-subtle hover:border-white/15 transition-all grid grid-cols-1 md:grid-cols-4 items-center gap-4"
          >
            {/* Attribute Name */}
            <div>
              <span className="text-[10px] font-bold uppercase tracking-wider text-text-muted block">
                Attribute
              </span>
              <span className="text-xs font-bold text-text-primary">
                {key}
              </span>
            </div>

            {/* Raw Input Value */}
            <div>
              <span className="text-[10px] font-bold uppercase tracking-wider text-text-muted block mb-1">
                Raw Input Token
              </span>
              <span className="inline-block px-2.5 py-1 rounded bg-rose-500/10 border border-rose-500/25 text-rose-400 font-mono text-xs">
                {attr.raw_token || attr.value}
              </span>
            </div>

            {/* Refined Canonical Value */}
            <div>
              <span className="text-[10px] font-bold uppercase tracking-wider text-text-muted block mb-1">
                Refined Canonical Value
              </span>
              <div className="flex items-center gap-2">
                <ArrowRight className="w-3.5 h-3.5 text-accent-cyan shrink-0 hidden md:block" />
                <span className="inline-block px-2.5 py-1 rounded bg-emerald-500/10 border border-emerald-500/30 text-emerald-400 font-mono text-xs font-bold">
                  {attr.formatted_value || attr.value}
                </span>
              </div>
            </div>

            {/* Rule Applied */}
            <div>
              <span className="text-[10px] font-bold uppercase tracking-wider text-text-muted block">
                Rule / Vocabulary Applied
              </span>
              <span className="text-[11px] text-text-secondary leading-snug">
                {attr.rule_applied || "Direct LOV domain match"}
              </span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
