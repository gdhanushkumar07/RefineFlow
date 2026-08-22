"use client";

import { ExtractedAttributeValue } from "@/lib/types";
import { ArrowRight, Sliders, CheckCircle2, Sparkles } from "lucide-react";

interface RefineStageProps {
  attributes: Record<string, ExtractedAttributeValue>;
}

export function RefineStage({ attributes }: RefineStageProps) {
  const entries = Object.entries(attributes).filter(([_, v]) => v.value);

  return (
    <div className="space-y-8">
      {/* Header Banner */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between pb-4 border-b border-border-subtle gap-2">
        <div className="flex items-center gap-2.5">
          <div className="p-2 rounded-lg bg-accent-cyan/10 text-accent-cyan">
            <Sliders className="w-4 h-4" />
          </div>
          <div>
            <h3 className="text-sm font-bold uppercase tracking-wider text-text-primary">
              Deterministic Normalization & Refinement Engine
            </h3>
            <p className="text-xs text-text-muted mt-0.5">
              Side-by-side transformation of raw colloquial tokens into canonical e-commerce standards.
            </p>
          </div>
        </div>

        <span className="px-3 py-1 rounded-full text-xs font-mono font-bold text-accent-emerald bg-accent-emerald/10 border border-accent-emerald/25 self-start sm:self-auto">
          100% Deterministic • 0% LLM Drift
        </span>
      </div>

      {/* Transformations Grid */}
      <div className="space-y-4">
        {entries.map(([key, attr]) => (
          <div
            key={key}
            className="p-5 rounded-2xl bg-white/[0.02] border border-border-subtle hover:border-accent-cyan/30 hover:bg-white/[0.04] transition-all grid grid-cols-1 md:grid-cols-4 items-center gap-6"
          >
            {/* Attribute Name */}
            <div>
              <span className="text-[11px] font-bold uppercase tracking-wider text-text-muted block mb-1">
                Target Attribute
              </span>
              <span className="text-xs font-bold text-text-primary">
                {key}
              </span>
            </div>

            {/* Raw Input Token */}
            <div>
              <span className="text-[11px] font-bold uppercase tracking-wider text-text-muted block mb-1.5">
                Raw Input Token
              </span>
              <span className="inline-block px-3 py-1.5 rounded-lg bg-rose-500/10 border border-rose-500/25 text-rose-400 font-mono text-xs font-semibold">
                {attr.raw_token || attr.value}
              </span>
            </div>

            {/* Refined Canonical Value */}
            <div>
              <span className="text-[11px] font-bold uppercase tracking-wider text-text-muted block mb-1.5">
                Refined Canonical Value
              </span>
              <div className="flex items-center gap-2.5">
                <ArrowRight className="w-4 h-4 text-accent-cyan shrink-0 hidden md:block" />
                <span className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-emerald-500/10 border border-emerald-500/30 text-emerald-400 font-mono text-xs font-bold shadow-[0_0_10px_rgba(16,185,129,0.15)]">
                  <CheckCircle2 className="w-3.5 h-3.5" />
                  <span>{attr.formatted_value || attr.value}</span>
                </span>
              </div>
            </div>

            {/* Rule Applied */}
            <div>
              <span className="text-[11px] font-bold uppercase tracking-wider text-text-muted block mb-1">
                Normalization Rule / Standard
              </span>
              <span className="text-xs text-text-secondary leading-relaxed block font-mono text-[11px]">
                {attr.rule_applied || "Direct LOV domain match"}
              </span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
