"use client";

import { useState } from "react";
import { EnrichedRecordFlat } from "@/lib/types";
import { Copy, Check, Sparkles } from "lucide-react";

interface GeneratedContentTabsProps {
  record: EnrichedRecordFlat;
}

export function GeneratedContentTabs({ record }: GeneratedContentTabsProps) {
  const [activeTab, setActiveTab] = useState<"title" | "short" | "mob" | "inv" | "long">("title");
  const [copied, setCopied] = useState(false);

  const tabs = [
    { id: "title", label: "Title", val: record["Product Name"] || "", max: 200 },
    { id: "short", label: "Short (≤120)", val: record.SHORT_DESC || "", max: 120 },
    { id: "mob", label: "Mobile (≤80)", val: record.MOBILE_DESC || "", max: 80 },
    { id: "inv", label: "Invoice (≤40)", val: record.INVOICE_DESC || "", max: 40 },
    { id: "long", label: "Long Technical", val: record.LONG_DESC1 || "", max: 500 },
  ];

  const current = tabs.find((t) => t.id === activeTab) || tabs[0];
  const charLen = current.val.length;
  const isOver = charLen > current.max;

  const handleCopy = () => {
    navigator.clipboard.writeText(current.val);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="p-6 rounded-2xl bg-white/[0.02] border border-border-subtle space-y-4">
      {/* Tab Navigation */}
      <div className="flex items-center gap-1.5 overflow-x-auto pb-2 border-b border-border-subtle">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id as any)}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold whitespace-nowrap transition-all ${
              activeTab === tab.id
                ? "bg-accent-cyan/15 text-accent-cyan border border-accent-cyan/30"
                : "text-text-muted hover:text-text-secondary hover:bg-white/[0.02]"
            }`}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {/* Content Editor / Viewer */}
      <div className="space-y-2">
        <div className="flex items-center justify-between text-xs">
          <span className="text-[11px] font-bold uppercase tracking-wider text-text-muted">
            Commerce Field Preview
          </span>
          <span
            className={`font-mono text-xs font-bold ${
              isOver ? "text-rose-400" : "text-emerald-400"
            }`}
          >
            {charLen} / {current.max} chars
          </span>
        </div>

        <div className="p-4 rounded-xl bg-bg-base/80 border border-border-subtle font-mono text-xs text-text-primary leading-relaxed min-h-[90px]">
          {current.val || "(Empty description)"}
        </div>
      </div>

      {/* Copy Button */}
      <div className="flex justify-end pt-1">
        <button
          onClick={handleCopy}
          className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg text-xs font-semibold text-accent-sky bg-accent-sky/10 border border-accent-sky/25 hover:bg-accent-sky/20 transition-all cursor-pointer"
        >
          {copied ? <Check className="w-3.5 h-3.5 text-accent-emerald" /> : <Copy className="w-3.5 h-3.5" />}
          <span>{copied ? "Copied to Clipboard!" : "Copy Active Field"}</span>
        </button>
      </div>
    </div>
  );
}
