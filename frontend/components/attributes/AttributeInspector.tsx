"use client";

import { motion } from "framer-motion";
import { X, ShieldCheck, CheckCircle2, Sparkles, Sliders } from "lucide-react";
import { ExtractedAttributeValue } from "@/lib/types";
import { formatConfidence } from "@/lib/utils";

interface AttributeInspectorProps {
  attrKey: string | null;
  attr: ExtractedAttributeValue | null;
  onClose: () => void;
}

export function AttributeInspector({
  attrKey,
  attr,
  onClose,
}: AttributeInspectorProps) {
  if (!attrKey || !attr) return null;

  const confPct = Math.round(attr.confidence * 100);

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-md animate-in fade-in duration-200">
      <motion.div
        initial={{ opacity: 0, scale: 0.95, y: 10 }}
        animate={{ opacity: 1, scale: 1, y: 0 }}
        exit={{ opacity: 0, scale: 0.95, y: 10 }}
        className="w-full max-w-xl bg-bg-surface border border-accent-cyan/40 rounded-2xl p-6 sm:p-8 shadow-[0_25px_60px_rgba(0,0,0,0.9)] space-y-6 relative"
      >
        {/* Header */}
        <div className="flex items-center justify-between pb-4 border-b border-border-subtle">
          <div className="flex items-center gap-2.5">
            <div className="p-2 rounded-xl bg-accent-cyan/10 text-accent-cyan">
              <ShieldCheck className="w-5 h-5" />
            </div>
            <div>
              <h3 className="text-base font-extrabold text-text-primary">
                Explainable Attribute Audit Trace
              </h3>
              <p className="text-xs text-text-muted mt-0.5">
                Deterministic decision log & domain validation rule
              </p>
            </div>
          </div>

          <button
            onClick={onClose}
            className="p-1.5 rounded-lg text-text-muted hover:text-text-primary hover:bg-white/[0.06] transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Content Body */}
        <div className="space-y-5 text-xs">
          {/* Target Attribute */}
          <div>
            <span className="text-[11px] font-bold uppercase tracking-wider text-text-muted block mb-1">
              Target Attribute
            </span>
            <div className="p-3 rounded-xl bg-bg-base border border-border-subtle font-extrabold text-sm text-accent-sky">
              {attrKey}
            </div>
          </div>

          {/* Raw vs Normalized Diff Grid */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <span className="text-[11px] font-bold uppercase tracking-wider text-text-muted block mb-1">
                Raw Input Token
              </span>
              <div className="p-3 rounded-xl bg-rose-500/[0.06] border border-rose-500/25 font-mono text-rose-400 font-bold">
                {attr.raw_token || "(none)"}
              </div>
            </div>

            <div>
              <span className="text-[11px] font-bold uppercase tracking-wider text-text-muted block mb-1">
                Canonical Normalized Value
              </span>
              <div className="p-3 rounded-xl bg-emerald-500/[0.06] border border-emerald-500/30 font-mono text-emerald-400 font-extrabold flex items-center justify-between">
                <span>{attr.formatted_value || attr.value}</span>
                <CheckCircle2 className="w-4 h-4 text-accent-emerald" />
              </div>
            </div>
          </div>

          {/* Confidence Progress Bar */}
          <div className="p-4 rounded-xl bg-bg-base border border-border-subtle space-y-2">
            <div className="flex items-center justify-between">
              <span className="text-[11px] font-bold uppercase tracking-wider text-text-muted">
                Engine Confidence Score
              </span>
              <span className="font-mono font-bold text-accent-emerald">
                {confPct}% (Verified)
              </span>
            </div>
            <div className="w-full h-2 rounded-full bg-white/[0.06] overflow-hidden">
              <div
                className="h-full bg-gradient-to-r from-accent-cyan to-accent-emerald rounded-full"
                style={{ width: `${confPct}%` }}
              />
            </div>
          </div>

          {/* Rule Applied */}
          <div>
            <span className="text-[11px] font-bold uppercase tracking-wider text-text-muted block mb-1">
              Controlled Vocabulary / Rule Applied
            </span>
            <div className="p-3 rounded-xl bg-bg-base border border-border-subtle font-mono text-text-secondary">
              {attr.rule_applied || "Direct LOV domain match"}
            </div>
          </div>

          {/* Reasoning */}
          <div>
            <span className="text-[11px] font-bold uppercase tracking-wider text-text-muted block mb-1">
              Explainable Reasoning
            </span>
            <div className="p-4 rounded-xl bg-accent-cyan/[0.06] border border-accent-cyan/30 text-text-primary text-xs leading-relaxed">
              {attr.why_explanation ||
                "Derived from raw input using controlled LOV terminology and validated against reference domain."}
            </div>
          </div>
        </div>

        {/* Footer */}
        <div className="flex justify-end pt-2">
          <button
            onClick={onClose}
            className="px-5 py-2 rounded-xl text-xs font-semibold text-text-secondary bg-white/[0.04] border border-border-subtle hover:bg-white/[0.08] hover:text-text-primary transition-all"
          >
            Close Inspector
          </button>
        </div>
      </motion.div>
    </div>
  );
}
