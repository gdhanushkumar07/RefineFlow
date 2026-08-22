"use client";

import { useState } from "react";
import { EnrichedRecordFlat } from "@/lib/types";
import { useRouter } from "next/navigation";
import { Search, ArrowUpRight, ExternalLink } from "lucide-react";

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
    <div className="rounded-3xl bg-bg-surface/90 border border-border-subtle overflow-hidden shadow-[0_20px_50px_rgba(0,0,0,0.5)]">
      {/* Search Header */}
      <div className="p-6 border-b border-border-subtle flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h3 className="text-sm font-bold uppercase tracking-wider text-text-primary">
            Recent Catalog Evaluation Stream ({filteredRecords.length} records)
          </h3>
          <p className="text-xs text-text-muted mt-0.5">
            Click any record to inspect and test in the 6-stage enrichment workspace.
          </p>
        </div>

        <div className="relative w-full sm:w-72">
          <Search className="w-4 h-4 text-text-muted absolute left-3.5 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search MPN, description, mfr..."
            className="w-full bg-bg-base/90 border border-border-subtle focus:border-accent-cyan rounded-xl pl-10 pr-4 py-2 text-xs font-mono text-text-primary focus:outline-none focus:ring-1 focus:ring-accent-cyan transition-all"
          />
        </div>
      </div>

      {/* Table Container */}
      <div className="overflow-x-auto max-h-[550px]">
        <table className="w-full text-left text-xs border-collapse">
          <thead className="bg-bg-base/95 sticky top-0 z-10 text-[11px] font-bold uppercase text-text-muted border-b border-border-subtle backdrop-blur-md">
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
          <tbody className="divide-y divide-white/[0.03]">
            {filteredRecords.map((rec, idx) => {
              const isVer = (rec.ENRICHMENT_STATUS || "VERIFIED") === "VERIFIED";
              return (
                <tr
                  key={idx}
                  onClick={() => handleRowClick(rec)}
                  className="hover:bg-accent-sky/[0.05] transition-colors cursor-pointer group"
                >
                  <td className="py-3.5 px-5 font-mono text-text-muted">{idx + 1}</td>
                  <td className="py-3.5 px-5 font-mono font-bold text-accent-sky group-hover:text-white transition-colors">
                    {rec.Mfg_Part_Num || "-"}
                  </td>
                  <td className="py-3.5 px-5 max-w-sm truncate text-text-secondary">
                    {rec.Part_Desc || "-"}
                  </td>
                  <td className="py-3.5 px-5 font-semibold text-text-primary">
                    {rec.MANUFACTURER_NAME || "-"}
                  </td>
                  <td className="py-3.5 px-5 text-[11px] text-accent-cyan font-mono">
                    {rec.Classpath || "-"}
                  </td>
                  <td
                    className={`py-3.5 px-5 font-mono font-bold ${
                      isVer ? "text-accent-emerald" : "text-accent-amber"
                    }`}
                  >
                    {Math.round(rec.QUALITY_SCORE || 100)}
                  </td>
                  <td className="py-3.5 px-5">
                    <span
                      className={`inline-flex items-center gap-1 px-3 py-1 rounded-full text-[10px] font-bold font-mono uppercase ${
                        isVer
                          ? "bg-accent-emerald/10 text-accent-emerald border border-accent-emerald/25"
                          : "bg-accent-amber/10 text-accent-amber border border-accent-amber/25"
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
