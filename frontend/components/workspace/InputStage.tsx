"use client";

import { Sparkles } from "lucide-react";
import { ProductInputRow } from "@/lib/types";

interface InputStageProps {
  inputData: ProductInputRow;
  onChangeInput: (key: keyof ProductInputRow, value: string) => void;
  onAnalyze: () => void;
  isLoading: boolean;
}

export function InputStage({
  inputData,
  onChangeInput,
  onAnalyze,
  isLoading,
}: InputStageProps) {
  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="space-y-1.5">
          <label className="text-[11px] font-bold uppercase tracking-wider text-text-muted">
            Manufacturer Part Number (MPN)
          </label>
          <input
            type="text"
            value={inputData.Mfg_Part_Num || ""}
            onChange={(e) => onChangeInput("Mfg_Part_Num", e.target.value)}
            placeholder="e.g. C5807"
            className="w-full bg-bg-base/80 border border-border-subtle focus:border-accent-cyan rounded-lg px-3.5 py-2.5 text-xs font-mono text-text-primary focus:outline-none focus:ring-1 focus:ring-accent-cyan transition-all"
          />
        </div>

        <div className="space-y-1.5">
          <label className="text-[11px] font-bold uppercase tracking-wider text-text-muted">
            Part Manufacturer String
          </label>
          <input
            type="text"
            value={inputData.Part_Manuf || ""}
            onChange={(e) => onChangeInput("Part_Manuf", e.target.value)}
            placeholder="e.g. NIBCO Inc (5807)"
            className="w-full bg-bg-base/80 border border-border-subtle focus:border-accent-cyan rounded-lg px-3.5 py-2.5 text-xs font-mono text-text-primary focus:outline-none focus:ring-1 focus:ring-accent-cyan transition-all"
          />
        </div>

        <div className="space-y-1.5 md:col-span-2">
          <label className="text-[11px] font-bold uppercase tracking-wider text-text-muted">
            Raw Catalogue Description
          </label>
          <textarea
            rows={3}
            value={inputData.Part_Desc || ""}
            onChange={(e) => onChangeInput("Part_Desc", e.target.value)}
            placeholder="e.g. NIBCO C5807 1/2 in Copper Wrot Solder Pressure 90-Degree Elbow Fitting"
            className="w-full bg-bg-base/80 border border-border-subtle focus:border-accent-cyan rounded-lg px-3.5 py-2.5 text-xs font-mono text-text-primary focus:outline-none focus:ring-1 focus:ring-accent-cyan transition-all"
          />
        </div>

        <div className="space-y-1.5">
          <label className="text-[11px] font-bold uppercase tracking-wider text-text-muted">
            Raw Brand Candidate
          </label>
          <input
            type="text"
            value={inputData.DIB_Brand || inputData.E1_Brand || ""}
            onChange={(e) => onChangeInput("DIB_Brand", e.target.value)}
            placeholder="e.g. NIBCO"
            className="w-full bg-bg-base/80 border border-border-subtle focus:border-accent-cyan rounded-lg px-3.5 py-2.5 text-xs font-mono text-text-primary focus:outline-none focus:ring-1 focus:ring-accent-cyan transition-all"
          />
        </div>

        <div className="flex items-end justify-end">
          <button
            onClick={onAnalyze}
            disabled={isLoading}
            className="w-full sm:w-auto inline-flex items-center justify-center gap-2 px-6 py-2.5 rounded-lg text-xs font-bold text-white bg-sky-600 border border-sky-400/40 hover:bg-sky-500 shadow-[0_0_20px_rgba(2,132,199,0.4)] disabled:opacity-50 transition-all cursor-pointer"
          >
            <Sparkles className="w-3.5 h-3.5" />
            <span>{isLoading ? "Enriching Product..." : "Analyze Product"}</span>
          </button>
        </div>
      </div>
    </div>
  );
}
