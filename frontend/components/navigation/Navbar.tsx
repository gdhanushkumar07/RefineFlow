"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { ArrowUpRight, Sparkles, Download, Layers } from "lucide-react";
import { getExportCsvUrl } from "@/lib/api";

export function Navbar() {
  const pathname = usePathname();

  const links = [
    { name: "Workspace", href: "/workspace" },
    { name: "200-Item Evaluation", href: "/evaluation" },
    { name: "Review Queue", href: "/review" },
    { name: "How It Works", href: "/#how-it-works" },
  ];

  return (
    <header className="sticky top-0 z-50 bg-bg-base/80 backdrop-blur-xl border-b border-border-subtle">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
        {/* Brand */}
        <Link href="/" className="flex items-center gap-3 group">
          <div className="w-2.5 h-2.5 rounded-full bg-accent-cyan shadow-[0_0_10px_#06b6d4] group-hover:scale-125 transition-transform" />
          <span className="font-extrabold text-lg tracking-tight text-text-primary">
            Refine<span className="text-accent-sky">IQ</span>
          </span>
          <span className="text-[10px] font-bold tracking-wider uppercase px-2 py-0.5 rounded-full bg-accent-cyan/10 text-accent-cyan border border-accent-cyan/25">
            UNIHACK 2026
          </span>
        </Link>

        {/* Links */}
        <nav className="hidden md:flex items-center gap-6">
          {links.map((link) => {
            const isActive = pathname === link.href;
            return (
              <Link
                key={link.name}
                href={link.href}
                className={`text-xs font-semibold tracking-wide transition-colors ${
                  isActive
                    ? "text-accent-sky"
                    : "text-text-secondary hover:text-text-primary"
                }`}
              >
                {link.name}
              </Link>
            );
          })}
        </nav>

        {/* Actions */}
        <div className="flex items-center gap-3">
          <a
            href={getExportCsvUrl(200)}
            target="_blank"
            rel="noreferrer"
            className="hidden sm:inline-flex items-center gap-1.5 px-3 py-1.5 rounded-md text-xs font-medium text-text-secondary bg-white/[0.03] border border-border-subtle hover:bg-white/[0.08] hover:text-text-primary transition-all"
          >
            <Download className="w-3.5 h-3.5" />
            <span>Export CSV</span>
          </a>

          <Link
            href="/workspace"
            className="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-md text-xs font-semibold text-white bg-sky-600 border border-sky-400/30 hover:bg-sky-500 shadow-[0_0_18px_rgba(2,132,199,0.4)] transition-all hover:scale-[1.02]"
          >
            <Sparkles className="w-3.5 h-3.5" />
            <span>Enrich Product</span>
          </Link>
        </div>
      </div>
    </header>
  );
}
