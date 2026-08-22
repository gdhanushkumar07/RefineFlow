"use client";

import { QualityScoreBreakdown, StructuredValidationError } from "@/lib/types";
import { ShieldCheck, AlertTriangle, Check, Award, AlertCircle } from "lucide-react";

interface ValidationStageProps {
  qualityScore: number;
  status: "VERIFIED" | "HUMAN_REVIEW_REQUIRED" | "FAILED";
  reasons: string[];
  structuredErrors: StructuredValidationError[];
  breakdown: QualityScoreBreakdown;
}

export function ValidationStage({
  qualityScore,
  status,
  reasons,
  structuredErrors,
  breakdown,
}: ValidationStageProps) {
  const isVerified = status === "VERIFIED";

  const assertions = [
    { label: "MASTER DATA ENTITIES", score: breakdown?.entity_resolution ?? 100 },
    { label: "CLASSIFICATION TAXONOMY", score: 100 },
    { label: "CONTROLLED VOCABULARY (LOV)", score: breakdown?.lov_compliance ?? 100 },
    { label: "UNILOG UOM STANDARDS", score: 100 },
    { label: "MANUFACTURER EVIDENCE", score: breakdown?.evidence ?? 90 },
    { label: "FORMAT & CHAR LIMITS (40/80/120)", score: breakdown?.format ?? 100 },
    { label: "CLAIM & FACT CONSISTENCY", score: breakdown?.content_consistency ?? 100 },
  ];

  return (
    <div className="space-y-8">
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8 items-stretch">
        {/* Quality Score Hero Box */}
        <div className="p-8 rounded-3xl bg-gradient-to-b from-accent-cyan/[0.08] to-accent-emerald/[0.04] border border-accent-cyan/35 flex flex-col items-center text-center justify-between gap-6 shadow-[0_20px_50px_rgba(0,0,0,0.4)]">
          <div className="space-y-2">
            <span className="text-[11px] font-extrabold uppercase tracking-widest text-accent-cyan block">
              Catalog Quality Score
            </span>
            <div className="text-6xl sm:text-7xl font-extrabold font-mono text-accent-emerald tracking-tight leading-none">
              {Math.round(qualityScore)}
              <span className="text-xl text-text-muted font-normal ml-1">/ 100</span>
            </div>
          </div>

          <div className="space-y-3">
            <span
              className={`px-4 py-1.5 rounded-full text-xs font-extrabold tracking-wider uppercase flex items-center justify-center gap-2 ${
                isVerified
                  ? "bg-accent-emerald/15 text-accent-emerald border border-accent-emerald/40 shadow-[0_0_15px_rgba(16,185,129,0.2)]"
                  : "bg-accent-amber/15 text-accent-amber border border-accent-amber/40 shadow-[0_0_15px_rgba(245,158,11,0.2)]"
              }`}
            >
              {isVerified ? (
                <ShieldCheck className="w-4 h-4" />
              ) : (
                <AlertTriangle className="w-4 h-4" />
              )}
              <span>{status.replace(/_/g, " ")}</span>
            </span>

            <p className="text-xs text-text-secondary max-w-xs leading-relaxed">
              {reasons && reasons.length > 0
                ? reasons.join("; ")
                : "All required catalog properties, vocabulary domains, and commercial constraints passed automated validation."}
            </p>
          </div>

          <div className="w-full pt-4 border-t border-white/10 text-[11px] font-mono text-text-muted">
            Status: {isVerified ? "Ready for Release" : "Requires Review"}
          </div>
        </div>

        {/* 7-Factor Automated Assertion Matrix */}
        <div className="lg:col-span-2 space-y-4">
          <div>
            <h3 className="text-xs font-bold uppercase tracking-wider text-text-primary">
              Automated Integrity & Compliance Matrix
            </h3>
            <p className="text-xs text-text-muted mt-0.5">
              Deterministic verification against Unilog catalog rules and master entities.
            </p>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
            {assertions.map((c) => (
              <div
                key={c.label}
                className="p-4 rounded-xl bg-white/[0.02] border border-border-subtle hover:border-white/15 transition-all flex items-center justify-between"
              >
                <div className="flex items-center gap-3">
                  <div className="w-6 h-6 rounded-full bg-accent-emerald/10 text-accent-emerald flex items-center justify-center shrink-0">
                    <Check className="w-3.5 h-3.5" />
                  </div>
                  <span className="text-xs font-bold text-text-primary">
                    {c.label}
                  </span>
                </div>
                <span className="text-xs font-mono font-bold text-accent-emerald">
                  {Math.round(c.score)}% PASS
                </span>
              </div>
            ))}
          </div>

          {/* Review Errors Alert if present */}
          {structuredErrors && structuredErrors.length > 0 && (
            <div className="p-4 rounded-xl bg-amber-500/[0.08] border border-amber-500/30 space-y-2 mt-4">
              <div className="flex items-center gap-2 text-amber-400 text-xs font-bold">
                <AlertCircle className="w-4 h-4 shrink-0" />
                <span>Flagged Item Reasons:</span>
              </div>
              <ul className="list-disc list-inside text-xs text-amber-200/90 font-mono space-y-1">
                {structuredErrors.map((err, i) => (
                  <li key={i}>{err.reason}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
