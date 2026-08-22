"use client";

import { Sparkles, FileText, Cpu, ArrowRight } from "lucide-react";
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
    <div className="space-y-8">
      {/* Editor Panel Header */}
      <div className="flex items-center justify-between pb-4 border-b border-border-subtle">
        <div className="flex items-center gap-2.5">
          <div className="p-2 rounded-lg bg-accent-cyan/10 text-accent-cyan">
            <FileText className="w-4 h-4" />
          </div>
          <div>
            <h3 className="text-sm font-bold text-text-primary uppercase tracking-wider">
              Raw Catalogue Record Editor
            </h3>
            <p className="text-xs text-text-muted mt-0.5">
              Enter or modify unformatted product parameters for automated catalog refinement.
            </p>
          </div>
        </div>

        <button
          onClick={onAnalyze}
          disabled={isLoading}
          className="inline-flex items-center gap-2 px-6 py-2.5 rounded-xl text-xs font-bold text-white bg-sky-600 border border-sky-400/40 hover:bg-sky-500 shadow-[0_0_20px_rgba(2,132,199,0.4)] disabled:opacity-50 transition-all cursor-pointer hover:scale-[1.02]"
        >
          <Sparkles className="w-4 h-4" />
          <span>{isLoading ? "Enriching..." : "Enrich Product"}</span>
          <ArrowRight className="w-3.5 h-3.5" />
        </button>
      </div>

      {/* Grid Inputs */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="space-y-2">
          <label className="text-xs font-bold uppercase tracking-wider text-text-secondary flex items-center justify-between">
            <span>Manufacturer Part Number (MPN)</span>
            <span className="text-[10px] text-text-muted font-mono">Mfg_Part_Num</span>
          </label>
          <input
            type="text"
            value={inputData.Mfg_Part_Num || ""}
            onChange={(e) => onChangeInput("Mfg_Part_Num", e.target.value)}
            placeholder="e.g. C5807"
            className="w-full bg-bg-base/90 border border-border-subtle focus:border-accent-cyan rounded-xl px-4 py-3 text-xs font-mono text-text-primary focus:outline-none focus:ring-1 focus:ring-accent-cyan transition-all"
          />
        </div>

        <div className="space-y-2">
          <label className="text-xs font-bold uppercase tracking-wider text-text-secondary flex items-center justify-between">
            <span>Part Manufacturer String</span>
            <span className="text-[10px] text-text-muted font-mono">Part_Manuf</span>
          </label>
          <input
            type="text"
            value={inputData.Part_Manuf || ""}
            onChange={(e) => onChangeInput("Part_Manuf", e.target.value)}
            placeholder="e.g. NIBCO Inc (5807)"
            className="w-full bg-bg-base/90 border border-border-subtle focus:border-accent-cyan rounded-xl px-4 py-3 text-xs font-mono text-text-primary focus:outline-none focus:ring-1 focus:ring-accent-cyan transition-all"
          />
        </div>

        <div className="space-y-2 md:col-span-2">
          <label className="text-xs font-bold uppercase tracking-wider text-text-secondary flex items-center justify-between">
            <span>Raw Catalog Description</span>
            <span className="text-[10px] text-text-muted font-mono">Part_Desc</span>
          </label>
          <textarea
            rows={3}
            value={inputData.Part_Desc || ""}
            onChange={(e) => onChangeInput("Part_Desc", e.target.value)}
            placeholder="e.g. NIBCO C5807 1/2 in Copper Wrot Solder Pressure 90-Degree Elbow Fitting"
            className="w-full bg-bg-base/90 border border-border-subtle focus:border-accent-cyan rounded-xl px-4 py-3 text-xs font-mono text-text-primary focus:outline-none focus:ring-1 focus:ring-accent-cyan transition-all leading-relaxed"
          />
        </div>

        <div className="space-y-2">
          <label className="text-xs font-bold uppercase tracking-wider text-text-secondary flex items-center justify-between">
            <span>Raw Brand String</span>
            <span className="text-[10px] text-text-muted font-mono">DIB_Brand / E1_Brand</span>
          </label>
          <input
            type="text"
            value={inputData.DIB_Brand || inputData.E1_Brand || ""}
            onChange={(e) => onChangeInput("DIB_Brand", e.target.value)}
            placeholder="e.g. NIBCO"
            className="w-full bg-bg-base/90 border border-border-subtle focus:border-accent-cyan rounded-xl px-4 py-3 text-xs font-mono text-text-primary focus:outline-none focus:ring-1 focus:ring-accent-cyan transition-all"
          />
        </div>
      </div>
    </div>
  );
}
