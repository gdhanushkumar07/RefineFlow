"use client";

import { useState } from "react";
import { EnrichedRecordFlat } from "@/lib/types";
import { Copy, Check } from "lucide-react";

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
    <div className="p-8 sm:p-9 rounded-3xl bg-white border border-warm-border shadow-card space-y-6 flex flex-col justify-between">
      <div className="space-y-4">
        {/* Tab Navigation */}
        <div className="flex items-center gap-1.5 overflow-x-auto pb-2 border-b border-warm-subtle bg-cream-surface p-1.5 rounded-2xl border">
          {tabs.map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id as any)}
              className={`px-3.5 py-1.5 rounded-xl text-xs font-semibold whitespace-nowrap transition-all cursor-pointer ${
                activeTab === tab.id
                  ? "bg-white text-ink-primary shadow-xs font-bold"
                  : "text-ink-muted hover:text-ink-primary hover:bg-white/40"
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>

        {/* Content Preview & Char Counter */}
        <div className="space-y-3">
          <div className="flex items-center justify-between text-xs">
            <span className="text-[11px] font-bold uppercase tracking-wider text-ink-muted">
              Generated Commerce Output
            </span>
            <div className="flex items-center gap-2">
              <span
                className={`font-mono text-xs font-bold ${
                  isOver ? "text-accent-rose" : "text-accent-emerald"
                }`}
              >
                {charLen} / {current.max} characters
              </span>
            </div>
          </div>

          {/* Char Limit Bar */}
          <div className="w-full h-1.5 rounded-full bg-warm-border overflow-hidden">
            <div
              className={`h-full rounded-full transition-all ${
                isOver ? "bg-accent-rose" : "bg-accent-emerald"
              }`}
              style={{ width: `${pct}%` }}
            />
          </div>

          <div className="p-5 rounded-2xl bg-cream-surface border border-warm-border font-mono text-xs text-ink-primary leading-relaxed min-h-[120px]">
            {current.val || "(Empty field value)"}
          </div>
        </div>
      </div>

      {/* Copy Button Action */}
      <div className="flex justify-end pt-2">
        <button
          onClick={handleCopy}
          className="inline-flex items-center gap-2 px-6 py-2.5 rounded-full text-xs font-bold text-white bg-ink-primary hover:bg-black transition-all cursor-pointer shadow-sm hover:scale-[1.02]"
        >
          {copied ? (
            <Check className="w-4 h-4 text-accent-emerald" />
          ) : (
            <Copy className="w-4 h-4 text-gold-light" />
          )}
          <span>{copied ? "Copied to Clipboard!" : "Copy Active Description"}</span>
        </button>
      </div>
    </div>
  );
}
