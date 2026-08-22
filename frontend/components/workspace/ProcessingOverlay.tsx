"use client";

import { motion } from "framer-motion";
import { Sparkles, CheckCircle2, Loader2 } from "lucide-react";

interface ProcessingOverlayProps {
  isLoading: boolean;
}

export function ProcessingOverlay({ isLoading }: ProcessingOverlayProps) {
  if (!isLoading) return null;

  const stages = [
    { label: "Input Sanitization & synthetic placeholder removal", status: "done" },
    { label: "Deterministic regex token parsing & hint extraction", status: "done" },
    { label: "5-Tier entity resolution against master directories", status: "active" },
    { label: "Constrained taxonomy classpath domain validation", status: "pending" },
    { label: "Domain-locked manufacturer specification evidence retrieval", status: "pending" },
    { label: "LOV controlled vocabulary extraction & deterministic normalization", status: "pending" },
    { label: "6-Factor automated assertion & quality scoring", status: "pending" },
  ];

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-md animate-in fade-in duration-200">
      <motion.div
        initial={{ opacity: 0, scale: 0.95 }}
        animate={{ opacity: 1, scale: 1 }}
        className="w-full max-w-md bg-bg-surface border border-accent-cyan/40 rounded-2xl p-6 shadow-[0_25px_60px_rgba(0,0,0,0.9)] space-y-5"
      >
        <div className="flex items-center gap-3 pb-3 border-b border-border-subtle">
          <div className="p-2 rounded-xl bg-accent-cyan/10 text-accent-cyan">
            <Sparkles className="w-5 h-5 animate-pulse" />
          </div>
          <div>
            <h3 className="text-sm font-extrabold text-text-primary">
              RefineIQ Pipeline Active
            </h3>
            <p className="text-xs text-text-muted">
              Running 11-stage deterministic enrichment engine...
            </p>
          </div>
        </div>

        <div className="space-y-2.5 text-xs font-mono">
          {stages.map((stage, idx) => (
            <motion.div
              key={stage.label}
              initial={{ opacity: 0, x: -10 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: idx * 0.08 }}
              className="flex items-center gap-2.5"
            >
              {idx < 3 ? (
                <CheckCircle2 className="w-4 h-4 text-accent-emerald shrink-0" />
              ) : idx === 3 ? (
                <Loader2 className="w-4 h-4 text-accent-cyan animate-spin shrink-0" />
              ) : (
                <div className="w-4 h-4 rounded-full border border-white/20 shrink-0" />
              )}
              <span
                className={`${
                  idx < 3
                    ? "text-text-primary"
                    : idx === 3
                    ? "text-accent-cyan font-bold"
                    : "text-text-muted"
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
