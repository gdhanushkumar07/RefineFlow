"use client";

import { Sparkles, FileText, ArrowRight } from "lucide-react";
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
      <div className="flex flex-col sm:flex-row sm:items-center justify-between pb-5 border-b border-warm-subtle gap-4">
        <div className="flex items-center gap-3">
          <div className="p-2.5 rounded-2xl bg-cream-muted text-ink-primary">
            <FileText className="w-4 h-4" />
          </div>
          <div>
            <span className="text-[10px] font-bold font-mono tracking-widest uppercase text-gold-dark block">
              INPUT SPECIFICATION
            </span>
            <h3 className="text-sm font-bold text-ink-primary uppercase tracking-wider">
              Raw Catalogue Record
            </h3>
          </div>
        </div>

        <button
          onClick={onAnalyze}
          disabled={isLoading}
          className="inline-flex items-center justify-center gap-2 px-7 py-2.5 rounded-full text-xs font-bold text-white bg-ink-primary hover:bg-black shadow-card disabled:opacity-50 transition-all cursor-pointer hover:scale-[1.02] self-start sm:self-auto"
        >
          <Sparkles className="w-3.5 h-3.5 text-gold-light" />
          <span>{isLoading ? "Enriching Product..." : "Analyze Product"}</span>
          <ArrowRight className="w-3.5 h-3.5" />
        </button>
      </div>

      {/* Grid Inputs */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="space-y-2">
          <label className="text-xs font-bold uppercase tracking-wider text-ink-secondary flex items-center justify-between">
            <span>Manufacturer Part Number (MPN)</span>
            <span className="text-[10px] text-ink-muted font-mono">Mfg_Part_Num</span>
          </label>
          <input
            type="text"
            value={inputData.Mfg_Part_Num || ""}
            onChange={(e) => onChangeInput("Mfg_Part_Num", e.target.value)}
            placeholder="e.g. C5807"
            className="w-full bg-cream-surface border border-warm-border focus:border-gold-dark rounded-2xl px-4 py-3 text-xs font-mono text-ink-primary focus:outline-none focus:ring-1 focus:ring-gold-dark transition-all shadow-xs"
          />
        </div>

        <div className="space-y-2">
          <label className="text-xs font-bold uppercase tracking-wider text-ink-secondary flex items-center justify-between">
            <span>Part Manufacturer String</span>
            <span className="text-[10px] text-ink-muted font-mono">Part_Manuf</span>
          </label>
          <input
            type="text"
            value={inputData.Part_Manuf || ""}
            onChange={(e) => onChangeInput("Part_Manuf", e.target.value)}
            placeholder="e.g. NIBCO Inc (5807)"
            className="w-full bg-cream-surface border border-warm-border focus:border-gold-dark rounded-2xl px-4 py-3 text-xs font-mono text-ink-primary focus:outline-none focus:ring-1 focus:ring-gold-dark transition-all shadow-xs"
          />
        </div>

        <div className="space-y-2 md:col-span-2">
          <label className="text-xs font-bold uppercase tracking-wider text-ink-secondary flex items-center justify-between">
            <span>Raw Catalog Description</span>
            <span className="text-[10px] text-ink-muted font-mono">Part_Desc</span>
          </label>
          <textarea
            rows={3}
            value={inputData.Part_Desc || ""}
            onChange={(e) => onChangeInput("Part_Desc", e.target.value)}
            placeholder="e.g. NIBCO C5807 1/2 in Copper Wrot Solder Pressure 90-Degree Elbow Fitting"
            className="w-full bg-cream-surface border border-warm-border focus:border-gold-dark rounded-2xl px-4 py-3 text-xs font-mono text-ink-primary focus:outline-none focus:ring-1 focus:ring-gold-dark transition-all leading-relaxed shadow-xs"
          />
        </div>

        <div className="space-y-2">
          <label className="text-xs font-bold uppercase tracking-wider text-ink-secondary flex items-center justify-between">
            <span>Raw Brand Candidate</span>
            <span className="text-[10px] text-ink-muted font-mono">DIB_Brand / E1_Brand</span>
          </label>
          <input
            type="text"
            value={inputData.DIB_Brand || inputData.E1_Brand || ""}
            onChange={(e) => onChangeInput("DIB_Brand", e.target.value)}
            placeholder="e.g. NIBCO"
            className="w-full bg-cream-surface border border-warm-border focus:border-gold-dark rounded-2xl px-4 py-3 text-xs font-mono text-ink-primary focus:outline-none focus:ring-1 focus:ring-gold-dark transition-all shadow-xs"
          />
        </div>
      </div>
    </div>
  );
}
