"use client";

import { useState } from "react";
import { EnrichedRecordFlat } from "@/lib/types";
import { Copy, Check, Sparkles, AlertCircle } from "lucide-react";

interface GeneratedContentTabsProps {
  record: EnrichedRecordFlat;
}

export function GeneratedContentTabs({ record }: GeneratedContentTabsProps) {
  const [activeTab, setActiveTab] = useState<"title" | "short" | "mob" | "inv" | "long">("title");
  const [copied, setCopied] = useState(false);

  const tabs = [
    { id: "title", label: "Product Title", val: record["Product Name"] || "", max: 200 },
    { id: "short", label: "Short (≤120)", val: record.SHORT_DESC || "", max: 120 },
    { id: "mob", label: "Mobile (≤80)", val: record.MOBILE_DESC || "", max: 80 },
    { id: "inv", label: "Invoice (≤40)", val: record.INVOICE_DESC || "", max: 40 },
    { id: "long", label: "Long Technical", val: record.LONG_DESC1 || "", max: 500 },
  ];

  const current = tabs.find((t) => t.id === activeTab) || tabs[0];
  const charLen = current.val.length;
  const isOver = charLen > current.max;
  const pct = Math.min(100, Math.round((charLen / current.max) * 100));

  const handleCopy = () => {
    navigator.clipboard.writeText(current.val);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="p-7 rounded-3xl bg-white/[0.02] border border-border-subtle space-y-6 flex flex-col justify-between">
      <div className="space-y-4">
        {/* Tab Navigation */}
        <div className="flex items-center gap-2 overflow-x-auto pb-2 border-b border-border-subtle">
          {tabs.map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id as any)}
              className={`px-3.5 py-2 rounded-xl text-xs font-semibold whitespace-nowrap transition-all cursor-pointer ${
                activeTab === tab.id
                  ? "bg-accent-cyan/15 text-accent-cyan border border-accent-cyan/30 shadow-[0_0_12px_rgba(6,182,212,0.15)]"
                  : "text-text-muted hover:text-text-secondary hover:bg-white/[0.03]"
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>

        {/* Content Preview & Char Counter */}
        <div className="space-y-3">
          <div className="flex items-center justify-between text-xs">
            <span className="text-[11px] font-bold uppercase tracking-wider text-text-muted">
              Commerce Field Output
            </span>
            <div className="flex items-center gap-2">
              <span
                className={`font-mono text-xs font-bold ${
                  isOver ? "text-rose-400" : "text-emerald-400"
                }`}
              >
                {charLen} / {current.max} characters
              </span>
            </div>
          </div>

          {/* Char Limit Bar */}
          <div className="w-full h-1.5 rounded-full bg-white/[0.06] overflow-hidden">
            <div
              className={`h-full rounded-full transition-all ${
                isOver ? "bg-rose-500" : "bg-emerald-500"
              }`}
              style={{ width: `${pct}%` }}
            />
          </div>

          <div className="p-4 rounded-2xl bg-bg-base/90 border border-border-subtle font-mono text-xs text-text-primary leading-relaxed min-h-[110px]">
            {current.val || "(Empty field value)"}
          </div>
        </div>
      </div>

      {/* Copy Button Action */}
      <div className="flex justify-end pt-2">
        <button
          onClick={handleCopy}
          className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl text-xs font-bold text-accent-sky bg-accent-sky/10 border border-accent-sky/25 hover:bg-accent-sky/20 transition-all cursor-pointer shadow-[0_0_15px_rgba(56,189,248,0.15)]"
        >
          {copied ? (
            <Check className="w-4 h-4 text-accent-emerald" />
          ) : (
            <Copy className="w-4 h-4" />
          )}
          <span>{copied ? "Copied to Clipboard!" : "Copy Active Description"}</span>
        </button>
      </div>
    </div>
  );
}
