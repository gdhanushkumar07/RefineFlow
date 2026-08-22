"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { ArrowRight, Database, Download, Layers } from "lucide-react";
import { fetchDatasets, getExportCsvUrl } from "@/lib/api";
import { DatasetMetadata } from "@/lib/types";

export function Navbar() {
  const pathname = usePathname();
  const [datasets, setDatasets] = useState<DatasetMetadata[]>([]);
  const [activeDataset, setActiveDataset] = useState<string>("sample_200");

  useEffect(() => {
    fetchDatasets()
      .then((res) => {
        setDatasets(res.datasets);
        if (res.active_dataset_id) {
          setActiveDataset(res.active_dataset_id);
        }
      })
      .catch(() => {});
  }, [pathname]);

  const links = [
    { name: "Workspace", href: "/workspace" },
    { name: "Evaluation Console", href: "/evaluation" },
    { name: "Review Queue", href: "/review" },
    { name: "Data Sources", href: "/sources" },
  ];

  const currentDs = datasets.find((d) => d.id === activeDataset) || datasets[0];

  return (
    <header className="sticky top-4 z-50 w-full px-4 sm:px-6 lg:px-8 max-w-6xl mx-auto">
      <div className="bg-[#EFEBE3]/90 backdrop-blur-xl border border-warm-border rounded-full px-4 sm:px-6 h-14 flex items-center justify-between shadow-subtle">
        {/* Brand */}
        <Link href="/" className="flex items-center gap-2.5 group">
          <div className="w-2.5 h-2.5 rounded-full bg-gold shadow-[0_0_8px_rgba(180,140,54,0.6)] group-hover:scale-125 transition-transform" />
          <span className="font-extrabold text-base tracking-tight text-ink-primary">
            Refine<span className="text-gold">IQ</span>
          </span>
          <span className="text-[10px] font-bold tracking-widest uppercase px-2 py-0.5 rounded-full bg-gold-soft text-gold-dark border border-gold-border hidden sm:inline-block">
            UNIHACK 2026
          </span>
        </Link>

        {/* Links Container */}
        <nav className="hidden md:flex items-center gap-1 bg-[#E4DFD5] rounded-full p-1 border border-warm-subtle/60">
          {links.map((link) => {
            const isActive = pathname === link.href;
            return (
              <Link
                key={link.name}
                href={link.href}
                className={`text-xs font-semibold px-3.5 py-1.5 rounded-full transition-all ${
                  isActive
                    ? "bg-white text-ink-primary shadow-sm font-bold"
                    : "text-ink-secondary hover:text-ink-primary hover:bg-white/40"
                }`}
              >
                {link.name}
              </Link>
            );
          })}
        </nav>

        {/* Actions & Dataset Indicator */}
        <div className="flex items-center gap-2 sm:gap-3">
          {currentDs && (
            <Link
              href="/sources"
              className="hidden lg:inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-[11px] font-mono font-bold text-ink-secondary bg-white/70 border border-warm-border hover:bg-white hover:text-gold-dark transition-all"
              title="Click to view & change active data source"
            >
              <Database className="w-3 h-3 text-gold-dark" />
              <span>{currentDs.total_rows.toLocaleString()} Products</span>
            </Link>
          )}

          <a
            href={getExportCsvUrl(currentDs?.id || "sample_200")}
            target="_blank"
            rel="noreferrer"
            className="hidden sm:inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-semibold text-ink-secondary bg-white/70 border border-warm-border hover:bg-white hover:text-ink-primary transition-all shadow-xs"
            title="Export CSV for active dataset"
          >
            <Download className="w-3.5 h-3.5" />
            <span>Export</span>
          </a>

          <Link
            href="/workspace"
            className="inline-flex items-center gap-1.5 px-4 sm:px-5 py-2 rounded-full text-xs font-bold text-white bg-ink-primary hover:bg-black shadow-sm transition-all hover:scale-[1.02] cursor-pointer"
          >
            <span>Enrich Product</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </Link>
        </div>
      </div>
    </header>
  );
}
