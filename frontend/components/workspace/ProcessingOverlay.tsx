"use client";

import { motion } from "framer-motion";
import { Sparkles, CheckCircle2, Loader2 } from "lucide-react";

interface ProcessingOverlayProps {
  isLoading: boolean;
}

export function ProcessingOverlay({ isLoading }: ProcessingOverlayProps) {
  if (!isLoading) return null;

  const stages = [
    { label: "Sanitizing input & stripping synthetic placeholders", status: "done" },
    { label: "Deterministic token parsing & attribute hints", status: "done" },
    { label: "5-Tier entity resolution against 83 master directories", status: "active" },
    { label: "Constrained taxonomy classpath domain validation", status: "pending" },
    { label: "Retrieving domain-locked manufacturer evidence", status: "pending" },
    { label: "LOV attribute extraction & deterministic UOM normalization", status: "pending" },
    { label: "6-Factor assertion checks & quality scoring", status: "pending" },
  ];

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/35 backdrop-blur-sm animate-in fade-in duration-200">
      <motion.div
        initial={{ opacity: 0, scale: 0.96 }}
        animate={{ opacity: 1, scale: 1 }}
        className="w-full max-w-md bg-white border border-warm-border rounded-3xl p-7 shadow-elevated space-y-6"
      >
        <div className="flex items-center gap-3 pb-4 border-b border-warm-subtle">
          <div className="p-2.5 rounded-2xl bg-gold-soft text-gold-dark border border-gold-border">
            <Sparkles className="w-5 h-5 animate-pulse" />
          </div>
          <div>
            <span className="text-[10px] font-bold font-mono tracking-widest uppercase text-gold-dark block">
              PIPELINE ACTIVE
            </span>
            <h3 className="text-sm font-extrabold text-ink-primary">
              Refining Product Intelligence
            </h3>
          </div>
        </div>

        <div className="space-y-3 text-xs font-mono">
          {stages.map((stage, idx) => (
            <motion.div
              key={stage.label}
              initial={{ opacity: 0, x: -8 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: idx * 0.06 }}
              className="flex items-center gap-3"
            >
              {idx < 3 ? (
                <CheckCircle2 className="w-4 h-4 text-accent-emerald shrink-0" />
              ) : idx === 3 ? (
                <Loader2 className="w-4 h-4 text-gold-dark animate-spin shrink-0" />
              ) : (
                <div className="w-4 h-4 rounded-full border border-warm-border shrink-0" />
              )}
              <span
                className={`${
                  idx < 3
                    ? "text-ink-primary font-medium"
                    : idx === 3
                    ? "text-gold-dark font-bold"
                    : "text-ink-muted"
                }`}
              >
                {stage.label}
              </span>
            </motion.div>
          ))}
        </div>
      </motion.div>
    </div>
  );
}
