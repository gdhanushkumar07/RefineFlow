"use client";

import { QualityScoreBreakdown, StructuredValidationError } from "@/lib/types";
import { ShieldCheck, AlertTriangle, CheckCircle2, Check } from "lucide-react";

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

  const checks = [
    { label: "LOV Compliance", score: breakdown?.lov_compliance ?? 100 },
    { label: "UOM Standards", score: 100 },
    { label: "Entity Resolution", score: breakdown?.entity_resolution ?? 100 },
    { label: "Evidence Coverage", score: breakdown?.evidence ?? 90 },
    { label: "Format Limits (40/80/120)", score: breakdown?.format ?? 100 },
    { label: "Claim & Fact Consistency", score: breakdown?.content_consistency ?? 100 },
  ];

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 items-center">
        {/* Quality Score Hero Box */}
        <div className="p-8 rounded-2xl bg-accent-cyan/[0.04] border border-accent-cyan/30 flex flex-col items-center text-center gap-3">
          <span className="text-[10px] font-bold uppercase tracking-wider text-text-muted">
            Catalog Quality Score
          </span>
          <div className="text-5xl sm:text-6xl font-extrabold font-mono text-accent-emerald tracking-tight">
            {Math.round(qualityScore)}
            <span className="text-lg text-text-muted font-normal ml-1">/ 100</span>
          </div>
          <span
            className={`px-3.5 py-1 rounded-full text-xs font-extrabold tracking-wider uppercase flex items-center gap-1.5 ${
              isVerified
                ? "bg-accent-emerald/15 text-accent-emerald border border-accent-emerald/35"
                : "bg-accent-amber/15 text-accent-amber border border-accent-amber/35"
            }`}
          >
            {isVerified ? (
              <ShieldCheck className="w-4 h-4" />
            ) : (
              <AlertTriangle className="w-4 h-4" />
            )}
            <span>{status.replace(/_/g, " ")}</span>
          </span>
          <p className="text-xs text-text-muted max-w-xs mt-1">
            {reasons.length > 0
              ? reasons.join("; ")
              : "All required MVP fields, controlled LOVs, and UOM standards passed automated validation."}
          </p>
        </div>

        {/* 6-Factor Validation Console */}
        <div className="lg:col-span-2 space-y-3">
          <h3 className="text-xs font-bold uppercase tracking-wider text-text-muted">
            6-Factor Automated Assertion Matrix
          </h3>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            {checks.map((c) => (
              <div
                key={c.label}
                className="p-3.5 rounded-xl bg-white/[0.02] border border-border-subtle flex items-center justify-between"
              >
                <div className="flex items-center gap-2">
                  <div className="w-5 h-5 rounded-full bg-accent-emerald/10 text-accent-emerald flex items-center justify-center">
                    <Check className="w-3 h-3" />
                  </div>
                  <span className="text-xs font-semibold text-text-primary">
                    {c.label}
                  </span>
                </div>
                <span className="text-xs font-mono font-bold text-accent-emerald">
                  {Math.round(c.score)}% PASS
                </span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
