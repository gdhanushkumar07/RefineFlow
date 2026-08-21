"use client";

import { EnrichedRecordFlat } from "@/lib/types";
import { useRouter } from "next/navigation";
import { ArrowUpRight } from "lucide-react";

interface BatchDataTableProps {
  records: EnrichedRecordFlat[];
}

export function BatchDataTable({ records }: BatchDataTableProps) {
  const router = useRouter();

  const handleRowClick = (rec: EnrichedRecordFlat) => {
    const params = new URLSearchParams();
    if (rec.Mfg_Part_Num) params.set("mpn", rec.Mfg_Part_Num);
    if (rec.Part_Desc) params.set("desc", rec.Part_Desc);
    if (rec.Part_Manuf) params.set("mfr", rec.Part_Manuf);
    router.push(`/workspace?${params.toString()}`);
  };

  return (
    <div className="rounded-2xl bg-bg-surface/80 border border-border-subtle overflow-hidden">
      <div className="p-4 border-b border-border-subtle flex items-center justify-between">
        <span className="text-xs font-bold uppercase tracking-wider text-text-muted">
          Dataset Activity ({records.length} items)
        </span>
        <span className="text-xs text-text-secondary">
          Click any row to inspect & edit in the enrichment workspace
        </span>
      </div>

      <div className="overflow-x-auto max-h-[500px]">
        <table className="w-full text-left text-xs border-collapse">
          <thead className="bg-bg-base/90 sticky top-0 z-10 text-[10px] font-bold uppercase text-text-muted border-b border-border-subtle">
            <tr>
              <th className="py-3 px-4">#</th>
              <th className="py-3 px-4">MPN</th>
              <th className="py-3 px-4">Raw Description</th>
              <th className="py-3 px-4">Resolved Mfr</th>
              <th className="py-3 px-4">Classpath</th>
              <th className="py-3 px-4">Score</th>
              <th className="py-3 px-4">Status</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-white/[0.03]">
            {records.map((rec, idx) => {
              const isVer = rec.ENRICHMENT_STATUS === "VERIFIED";
              return (
                <tr
                  key={idx}
                  onClick={() => handleRowClick(rec)}
                  className="hover:bg-accent-sky/[0.04] transition-colors cursor-pointer group"
                >
                  <td className="py-3 px-4 font-mono text-text-muted">{idx + 1}</td>
                  <td className="py-3 px-4 font-mono font-bold text-accent-sky">
                    {rec.Mfg_Part_Num || "-"}
                  </td>
                  <td className="py-3 px-4 max-w-xs truncate text-text-secondary">
                    {rec.Part_Desc || "-"}
                  </td>
                  <td className="py-3 px-4 font-semibold text-text-primary">
                    {rec.MANUFACTURER_NAME || "-"}
                  </td>
                  <td className="py-3 px-4 text-[11px] text-accent-cyan">
                    {rec.Classpath || "-"}
                  </td>
                  <td
                    className={`py-3 px-4 font-mono font-bold ${
                      isVer ? "text-accent-emerald" : "text-accent-amber"
                    }`}
                  >
                    {Math.round(rec.QUALITY_SCORE || 100)}
                  </td>
                  <td className="py-3 px-4">
                    <span
                      className={`inline-block px-2.5 py-0.5 rounded-full text-[10px] font-bold font-mono uppercase ${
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
