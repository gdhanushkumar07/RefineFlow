"use client";

import { ExtractedAttributeValue } from "@/lib/types";
import { ArrowRight, Sliders, CheckCircle2 } from "lucide-react";

interface RefineStageProps {
  attributes: Record<string, ExtractedAttributeValue>;
}

export function RefineStage({ attributes }: RefineStageProps) {
  const entries = Object.entries(attributes).filter(([_, v]) => v.value);

  return (
    <div className="space-y-8">
      {/* Header Banner */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between pb-4 border-b border-warm-subtle gap-2">
        <div className="flex items-center gap-3">
          <div className="p-2.5 rounded-2xl bg-gold-soft text-gold-dark border border-gold-border">
            <Sliders className="w-4 h-4" />
          </div>
          <div>
            <span className="text-[10px] font-bold font-mono tracking-widest uppercase text-gold-dark block">
              DETERMINISTIC NORMALIZATION
            </span>
            <h3 className="text-sm font-bold uppercase tracking-wider text-ink-primary">
              Refinement & Standardization Diff
            </h3>
          </div>
        </div>

        <span className="px-3.5 py-1 rounded-full text-xs font-mono font-bold text-accent-emerald bg-accent-emeraldBg border border-accent-emeraldBorder self-start sm:self-auto">
          100% Deterministic • 0% LLM Drift
        </span>
      </div>

      {/* Transformations Grid */}
      <div className="space-y-4">
        {entries.map(([key, attr]) => (
          <div
            key={key}
            className="p-6 rounded-3xl bg-white border border-warm-border hover:border-gold-border hover:shadow-subtle transition-all grid grid-cols-1 md:grid-cols-4 items-center gap-6"
          >
            {/* Attribute Name */}
            <div>
              <span className="text-[11px] font-bold uppercase tracking-wider text-ink-muted block mb-1">
                Target Attribute
              </span>
              <span className="text-xs font-extrabold text-ink-primary">
                {key}
              </span>
            </div>

            {/* Raw Input Token */}
            <div>
              <span className="text-[11px] font-bold uppercase tracking-wider text-ink-muted block mb-1.5">
                Raw Input Token
              </span>
              <span className="inline-block px-3 py-1.5 rounded-xl bg-accent-roseBg border border-accent-roseBorder text-accent-rose font-mono text-xs font-semibold">
                {attr.raw_token || attr.value}
              </span>
            </div>

            {/* Refined Canonical Value */}
            <div>
              <span className="text-[11px] font-bold uppercase tracking-wider text-ink-muted block mb-1.5">
                Refined Canonical Value
              </span>
              <div className="flex items-center gap-2.5">
                <ArrowRight className="w-4 h-4 text-gold-dark shrink-0 hidden md:block" />
                <span className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-accent-emeraldBg border border-accent-emeraldBorder text-accent-emerald font-mono text-xs font-bold shadow-xs">
                  <CheckCircle2 className="w-3.5 h-3.5" />
                  <span>{attr.formatted_value || attr.value}</span>
                </span>
              </div>
            </div>

            {/* Rule Applied */}
            <div>
              <span className="text-[11px] font-bold uppercase tracking-wider text-ink-muted block mb-1">
                Normalization Rule / Standard
              </span>
              <span className="text-xs text-ink-secondary leading-relaxed block font-mono text-[11px]">
                {attr.rule_applied || "Direct LOV domain match"}
              </span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
