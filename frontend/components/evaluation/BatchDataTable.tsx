"use client";

import { useState } from "react";
import { EnrichedRecordFlat } from "@/lib/types";
import { useRouter } from "next/navigation";
import { Search } from "lucide-react";

interface BatchDataTableProps {
  records: EnrichedRecordFlat[];
}

export function BatchDataTable({ records }: BatchDataTableProps) {
  const router = useRouter();
  const [searchQuery, setSearchQuery] = useState<string>("");

  const filteredRecords = records.filter((r) => {
    const q = searchQuery.toLowerCase();
    return (
      (r.Mfg_Part_Num || "").toLowerCase().includes(q) ||
      (r.Part_Desc || "").toLowerCase().includes(q) ||
      (r.MANUFACTURER_NAME || "").toLowerCase().includes(q) ||
      (r.Classpath || "").toLowerCase().includes(q)
    );
  });

  const handleRowClick = (rec: EnrichedRecordFlat) => {
    const params = new URLSearchParams();
    if (rec.Mfg_Part_Num) params.set("mpn", rec.Mfg_Part_Num);
    if (rec.Part_Desc) params.set("desc", rec.Part_Desc);
    if (rec.Part_Manuf) params.set("mfr", rec.Part_Manuf);
    router.push(`/workspace?${params.toString()}`);
  };

  return (
    <div className="rounded-3xl bg-white border border-warm-border overflow-hidden shadow-card">
      {/* Search Header */}
      <div className="p-6 border-b border-warm-subtle flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <span className="text-[10px] font-bold font-mono tracking-widest uppercase text-gold-dark block">
            BATCH DATA STREAM
          </span>
          <h3 className="text-sm font-bold uppercase tracking-wider text-ink-primary">
            Catalog Evaluation Stream ({filteredRecords.length} records)
          </h3>
          <p className="text-xs text-ink-muted mt-0.5">
            Click any record to inspect and test in the 6-stage enrichment workspace.
          </p>
        </div>

        <div className="relative w-full sm:w-72">
          <Search className="w-4 h-4 text-ink-muted absolute left-3.5 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search MPN, description, mfr..."
            className="w-full bg-cream-surface border border-warm-border focus:border-gold-dark rounded-full pl-10 pr-4 py-2 text-xs font-mono text-ink-primary focus:outline-none focus:ring-1 focus:ring-gold-dark transition-all shadow-xs"
          />
        </div>
      </div>

      {/* Table Container */}
      <div className="overflow-x-auto max-h-[550px]">
        <table className="w-full text-left text-xs border-collapse">
          <thead className="bg-cream-surface sticky top-0 z-10 text-[11px] font-bold uppercase text-ink-muted border-b border-warm-border">
            <tr>
              <th className="py-3.5 px-5">#</th>
              <th className="py-3.5 px-5">MPN</th>
              <th className="py-3.5 px-5">Raw Description</th>
              <th className="py-3.5 px-5">Resolved Mfr</th>
              <th className="py-3.5 px-5">Classpath</th>
              <th className="py-3.5 px-5">Score</th>
              <th className="py-3.5 px-5">Status</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-warm-subtle">
            {filteredRecords.map((rec, idx) => {
              const isVer = (rec.ENRICHMENT_STATUS || "VERIFIED") === "VERIFIED";
              return (
                <tr
                  key={idx}
                  onClick={() => handleRowClick(rec)}
                  className="hover:bg-cream-surface transition-colors cursor-pointer group"
                >
                  <td className="py-3.5 px-5 font-mono text-ink-muted">{idx + 1}</td>
                  <td className="py-3.5 px-5 font-mono font-bold text-ink-primary group-hover:text-gold-dark transition-colors">
                    {rec.Mfg_Part_Num || "-"}
                  </td>
                  <td className="py-3.5 px-5 max-w-sm truncate text-ink-secondary">
                    {rec.Part_Desc || "-"}
                  </td>
                  <td className="py-3.5 px-5 font-semibold text-ink-primary">
                    {rec.MANUFACTURER_NAME || "-"}
                  </td>
                  <td className="py-3.5 px-5 text-[11px] text-ink-muted font-mono">
                    {rec.Classpath || "-"}
                  </td>
                  <td
                    className={`py-3.5 px-5 font-mono font-bold ${
                      isVer ? "text-accent-emerald" : "text-gold-dark"
                    }`}
                  >
                    {Math.round(rec.QUALITY_SCORE || 100)}
                  </td>
                  <td className="py-3.5 px-5">
                    <span
                      className={`inline-flex items-center gap-1 px-3 py-1 rounded-full text-[10px] font-bold font-mono uppercase ${
                        isVer
                          ? "bg-accent-emeraldBg text-accent-emerald border border-accent-emeraldBorder"
                          : "bg-gold-soft text-gold-dark border border-gold-border"
                      }`}
                    >
                      {rec.ENRICHMENT_STATUS || "VERIFIED"}
                    </span>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}
