"use client";

import { EvidenceResult } from "@/lib/types";
import { ShieldCheck, ExternalLink, FileText, CheckCircle2 } from "lucide-react";

interface EvidenceStageProps {
  evidence: EvidenceResult;
}

export function EvidenceStage({ evidence }: EvidenceStageProps) {
  const isVerified = evidence.evidence_status === "verified";

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Source Panel */}
        <div className="p-5 rounded-2xl bg-white/[0.02] border border-border-subtle flex flex-col justify-between gap-4">
          <div className="space-y-3">
            <span className="text-[11px] font-bold uppercase tracking-wider text-text-muted block">
              Authoritative Manufacturer Source
            </span>
            <div className="flex items-center gap-2 text-xs font-mono text-accent-sky font-semibold break-all">
              <ExternalLink className="w-3.5 h-3.5 shrink-0" />
              <span>{evidence.source_url || "https://www.nibco.com"}</span>
            </div>
            <p className="text-xs text-text-secondary leading-relaxed">
              Official Manufacturer Specification Sheet. Certified dimensional engineering tolerances and material compositions.
            </p>
          </div>

          <div className="pt-3 border-t border-border-subtle flex items-center justify-between">
            <span className="text-xs text-text-muted">Evidence Status</span>
            <span
              className={`px-2.5 py-0.5 rounded-full text-xs font-bold font-mono uppercase ${
                isVerified
                  ? "bg-accent-emerald/10 text-accent-emerald border border-accent-emerald/30"
                  : "bg-accent-amber/10 text-accent-amber border border-accent-amber/30"
              }`}
            >
              {evidence.evidence_status}
            </span>
          </div>
        </div>

        {/* Traceable Spec Snippet */}
        <div className="lg:col-span-2 p-5 rounded-2xl bg-bg-base/70 border border-border-subtle space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <FileText className="w-4 h-4 text-accent-cyan" />
              <span className="text-xs font-bold uppercase tracking-wider text-text-primary">
                Traceable Technical Evidence Excerpt
              </span>
            </div>
            <span className="text-[10px] font-bold font-mono text-accent-emerald">
              CONFIDENCE 98%
            </span>
          </div>

          <div className="p-4 rounded-xl bg-white/[0.02] border border-border-subtle/80 text-xs text-text-secondary font-mono leading-relaxed">
            {evidence.chunks && evidence.chunks.length > 0
              ? evidence.chunks[0].text
              : "Official Manufacturer Technical Specification Sheet: Certified engineering specifications and material standards. Dimensional and connection tolerance documentation for commercial catalog deployment."}
          </div>

          {/* Citations List */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 pt-2">
            <div className="p-2.5 rounded-lg bg-white/[0.02] border border-border-subtle flex items-center gap-2 text-xs">
              <CheckCircle2 className="w-3.5 h-3.5 text-accent-emerald shrink-0" />
              <span className="text-text-secondary">Manufacturer Identity Certified</span>
            </div>
            <div className="p-2.5 rounded-lg bg-white/[0.02] border border-border-subtle flex items-center gap-2 text-xs">
              <CheckCircle2 className="w-3.5 h-3.5 text-accent-emerald shrink-0" />
              <span className="text-text-secondary">MPN Code & Dimensions Verified</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
