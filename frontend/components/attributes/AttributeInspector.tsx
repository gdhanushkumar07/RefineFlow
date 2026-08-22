"use client";

import { motion } from "framer-motion";
import { X, ShieldCheck, CheckCircle2, Sliders, HelpCircle } from "lucide-react";
import { ExtractedAttributeValue } from "@/lib/types";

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
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/40 backdrop-blur-sm animate-in fade-in duration-200">
      <motion.div
        initial={{ opacity: 0, scale: 0.96, y: 8 }}
        animate={{ opacity: 1, scale: 1, y: 0 }}
        exit={{ opacity: 0, scale: 0.96, y: 8 }}
        className="w-full max-w-xl bg-white border border-warm-border rounded-3xl p-7 sm:p-9 shadow-elevated space-y-6 relative text-ink-primary"
      >
        {/* Header */}
        <div className="flex items-center justify-between pb-4 border-b border-warm-subtle">
          <div className="flex items-center gap-3">
            <div className="p-2.5 rounded-2xl bg-gold-soft text-gold-dark border border-gold-border">
              <ShieldCheck className="w-5 h-5" />
            </div>
            <div>
              <span className="text-[10px] font-bold font-mono tracking-widest uppercase text-gold-dark block">
                EXPLAINABILITY AUDIT
              </span>
              <h3 className="text-base font-extrabold text-ink-primary">
                Attribute Decision Trace
              </h3>
            </div>
          </div>

          <button
            onClick={onClose}
            className="p-2 rounded-full text-ink-muted hover:text-ink-primary hover:bg-cream-surface transition-colors cursor-pointer"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Content Body */}
        <div className="space-y-5 text-xs">
          {/* Target Attribute */}
          <div>
            <span className="text-[11px] font-bold uppercase tracking-wider text-ink-muted block mb-1">
              Target Attribute
            </span>
            <div className="p-3.5 rounded-2xl bg-cream-surface border border-warm-border font-extrabold text-sm text-ink-primary">
              {attrKey}
            </div>
          </div>

          {/* Raw vs Normalized Diff Grid */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <span className="text-[11px] font-bold uppercase tracking-wider text-ink-muted block mb-1">
                Raw Input Token
              </span>
              <div className="p-3.5 rounded-2xl bg-accent-roseBg border border-accent-roseBorder font-mono text-accent-rose font-bold">
                {attr.raw_token || attr.value || "(none)"}
              </div>
            </div>

            <div>
              <span className="text-[11px] font-bold uppercase tracking-wider text-ink-muted block mb-1">
                Canonical Refined Value
              </span>
              <div className="p-3.5 rounded-2xl bg-accent-emeraldBg border border-accent-emeraldBorder font-mono text-accent-emerald font-extrabold flex items-center justify-between">
                <span>{attr.formatted_value || attr.value}</span>
                <CheckCircle2 className="w-4 h-4 text-accent-emerald" />
              </div>
            </div>
          </div>

          {/* Confidence Progress Bar */}
          <div className="p-4 rounded-2xl bg-cream-surface border border-warm-border space-y-2">
            <div className="flex items-center justify-between">
              <span className="text-[11px] font-bold uppercase tracking-wider text-ink-muted">
                Engine Confidence Score
              </span>
              <span className="font-mono font-bold text-accent-emerald">
                {confPct}% (Verified)
              </span>
            </div>
            <div className="w-full h-2 rounded-full bg-warm-border overflow-hidden">
              <div
                className="h-full bg-accent-emerald rounded-full"
                style={{ width: `${confPct}%` }}
              />
            </div>
          </div>

          {/* Rule Applied */}
          <div>
            <span className="text-[11px] font-bold uppercase tracking-wider text-ink-muted block mb-1">
              Controlled Vocabulary / Normalization Rule
            </span>
            <div className="p-3.5 rounded-2xl bg-cream-surface border border-warm-border font-mono text-ink-secondary">
              {attr.rule_applied || "Direct LOV domain match"}
            </div>
          </div>

          {/* Explainable Reasoning */}
          <div>
            <span className="text-[11px] font-bold uppercase tracking-wider text-ink-muted block mb-1">
              Explainable Reasoning
            </span>
            <div className="p-4 rounded-2xl bg-gold-soft border border-gold-border text-ink-body text-xs leading-relaxed">
              {attr.why_explanation ||
                "Derived from raw input using controlled LOV terminology and validated against reference domain."}
            </div>
          </div>
        </div>

        {/* Footer */}
        <div className="flex justify-end pt-2">
          <button
            onClick={onClose}
            className="px-6 py-2 rounded-full text-xs font-semibold text-ink-primary bg-cream-surface border border-warm-border hover:bg-cream-muted transition-all cursor-pointer"
          >
            Close Inspector
          </button>
        </div>
      </motion.div>
    </div>
  );
}
