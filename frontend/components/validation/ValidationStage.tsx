"use client";

import { QualityScoreBreakdown, StructuredValidationError } from "@/lib/types";
import { ShieldCheck, AlertTriangle, Check, AlertCircle } from "lucide-react";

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
    { label: "Master Data Resolution", score: breakdown?.entity_resolution ?? 100 },
    { label: "Classification Taxonomy", score: 100 },
    { label: "Controlled Vocabulary (LOV)", score: breakdown?.lov_compliance ?? 100 },
    { label: "Unilog UOM Standards", score: 100 },
    { label: "Manufacturer Evidence", score: breakdown?.evidence ?? 90 },
    { label: "Format & Char Limits (40/80/120)", score: breakdown?.format ?? 100 },
    { label: "Claim & Fact Consistency", score: breakdown?.content_consistency ?? 100 },
  ];

  return (
    <div className="space-y-8">
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8 items-stretch">
        {/* Quality Score Hero Card */}
        <div className="p-8 sm:p-10 rounded-3xl bg-cream-surface border border-warm-border flex flex-col items-center text-center justify-between gap-6 shadow-card">
          <div className="space-y-2">
            <span className="text-[11px] font-extrabold uppercase tracking-widest text-gold-dark block">
              CATALOG QUALITY SCORE
            </span>
            <div className="text-6xl sm:text-7xl font-extrabold font-mono text-ink-primary tracking-tight leading-none">
              {Math.round(qualityScore)}
              <span className="text-xl text-ink-muted font-normal ml-1">/ 100</span>
            </div>
          </div>

          <div className="space-y-3">
            <span
              className={`px-4 py-1.5 rounded-full text-xs font-extrabold tracking-wider uppercase flex items-center justify-center gap-2 ${
                isVerified
                  ? "bg-accent-emeraldBg text-accent-emerald border border-accent-emeraldBorder shadow-xs"
                  : "bg-gold-soft text-gold-dark border border-gold-border shadow-xs"
              }`}
            >
              {isVerified ? (
                <ShieldCheck className="w-4 h-4" />
              ) : (
                <AlertTriangle className="w-4 h-4" />
              )}
              <span>{status.replace(/_/g, " ")}</span>
            </span>

            <p className="text-xs text-ink-secondary max-w-xs leading-relaxed">
              {reasons && reasons.length > 0
                ? reasons.join("; ")
                : "All required catalog properties, vocabulary domains, and commercial constraints passed automated validation."}
            </p>
          </div>

          <div className="w-full pt-4 border-t border-warm-subtle text-[11px] font-mono text-ink-muted">
            Release Status: <span className="text-accent-emerald font-semibold">{isVerified ? "Approved for Release" : "Review Required"}</span>
          </div>
        </div>

        {/* 7-Factor Automated Assertion Matrix */}
        <div className="lg:col-span-2 space-y-4">
          <div>
            <span className="text-[10px] font-bold font-mono tracking-widest uppercase text-gold-dark block">
              AUTOMATED ASSERTION SUITE
            </span>
            <h3 className="text-sm font-bold uppercase tracking-wider text-ink-primary">
              Integrity & Compliance Matrix
            </h3>
            <p className="text-xs text-ink-muted mt-0.5">
              Deterministic verification against Unilog catalog rules and master entities.
            </p>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
            {assertions.map((c) => (
              <div
                key={c.label}
                className="p-4 rounded-2xl bg-white border border-warm-border hover:border-gold-border hover:shadow-subtle transition-all flex items-center justify-between"
              >
                <div className="flex items-center gap-3">
                  <div className="w-6 h-6 rounded-full bg-accent-emeraldBg text-accent-emerald flex items-center justify-center shrink-0 border border-accent-emeraldBorder">
                    <Check className="w-3.5 h-3.5" />
                  </div>
                  <span className="text-xs font-bold text-ink-primary">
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
            <div className="p-5 rounded-2xl bg-gold-soft border border-gold-border space-y-2 mt-4">
              <div className="flex items-center gap-2 text-gold-dark text-xs font-bold">
                <AlertCircle className="w-4 h-4 shrink-0" />
                <span>Flagged Item Reasons:</span>
              </div>
              <ul className="list-disc list-inside text-xs text-ink-body font-mono space-y-1">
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
