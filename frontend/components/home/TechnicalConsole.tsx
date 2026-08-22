"use client";

import { motion } from "framer-motion";
import { ShieldCheck, Cpu, Database, Search, Sliders, CheckCircle2, Terminal } from "lucide-react";

export function TechnicalConsole() {
  const nodes = [
    { id: "raw", label: "Raw Catalog", sub: "Sanitized Input", icon: Database },
    { id: "parse", label: "Token Parser", sub: "Fast Regex Hints", icon: Terminal },
    { id: "entity", label: "Master Data", sub: "83 Mfrs & Brands", icon: Search },
    { id: "lov", label: "Controlled LOV", sub: "Category Domains", icon: Cpu, active: true },
    { id: "evidence", label: "Evidence RAG", sub: "Domain Spec Docs", icon: ShieldCheck },
    { id: "normalizer", label: "Normalizer", sub: "Deterministic UOM", icon: Sliders },
    { id: "validator", label: "Validator", sub: "6-Factor Assertions", icon: CheckCircle2 },
    { id: "ready", label: "Commerce Ready", sub: "Standardized Output", icon: CheckCircle2 },
  ];

  return (
    <section className="w-full max-w-6xl mx-auto px-4 sm:px-6 my-16">
      <div className="rounded-3xl bg-[#090C12] border border-[#1E2538] shadow-console overflow-hidden text-console-text relative">
        {/* Top Window Header */}
        <div className="px-6 py-4 bg-[#0E121B] border-b border-[#1A2234] flex items-center justify-between">
          <div className="flex items-center gap-3">
            {/* macOS traffic light buttons */}
            <div className="flex items-center gap-1.5">
              <div className="w-3 h-3 rounded-full bg-[#FF5F56]" />
              <div className="w-3 h-3 rounded-full bg-[#FFBD2E]" />
              <div className="w-3 h-3 rounded-full bg-[#27C93F]" />
            </div>

            {/* Address Bar */}
            <div className="hidden sm:flex items-center gap-2 px-3 py-1 rounded-md bg-[#161C2A] border border-[#232D42] text-[11px] font-mono text-[#8C9BB0]">
              <span className="text-[#38BDF8]">refineiq://</span>
              <span>product-enrichment/C5807</span>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <span className="text-[10px] font-mono text-[#8C9BB0] hidden sm:inline-block">
              LATENCY: 18ms • ZERO DRIFT
            </span>
            <span className="px-2.5 py-0.5 rounded-full text-[10px] font-mono font-bold uppercase bg-[#15803D]/20 text-[#4ADE80] border border-[#15803D]/40 flex items-center gap-1">
              <span className="w-1.5 h-1.5 rounded-full bg-[#4ADE80] animate-pulse" />
              <span>PIPELINE VERIFIED</span>
            </span>
          </div>
        </div>

        {/* Technical Architecture Canvas */}
        <div className="p-6 sm:p-10 space-y-8">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
            <div>
              <span className="text-[10px] font-bold font-mono tracking-widest uppercase text-[#D4AF37]">
                // SYSTEM ARCHITECTURE & DATA FLOW
              </span>
              <h3 className="text-xl font-bold text-white tracking-tight mt-0.5">
                Deterministic Execution Graph
              </h3>
            </div>
            <span className="text-xs text-[#7A889E] font-mono">
              Unilog Catalog Release Protocol v1.0
            </span>
          </div>

          {/* Node and Line Flow */}
          <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-8 gap-3 relative">
            {nodes.map((node, idx) => {
              const Icon = node.icon;
              return (
                <motion.div
                  key={node.id}
                  initial={{ opacity: 0, y: 10 }}
                  whileInView={{ opacity: 1, y: 0 }}
                  viewport={{ once: true }}
                  transition={{ delay: idx * 0.05 }}
                  className={`p-3.5 rounded-xl border flex flex-col justify-between gap-3 relative transition-all ${
                    node.active
                      ? "bg-[#141A28] border-[#D4AF37] shadow-[0_0_20px_rgba(212,175,55,0.2)] ring-1 ring-[#D4AF37]/50"
                      : "bg-[#0E121B] border-[#1C2335] hover:border-[#2E3A54]"
                  }`}
                >
                  {node.active && (
                    <div className="absolute -top-2.5 left-1/2 -translate-x-1/2 px-2 py-0.5 rounded-full bg-[#D4AF37] text-black text-[9px] font-bold font-mono uppercase tracking-wider whitespace-nowrap shadow-sm">
                      ACTIVE LOV
                    </div>
                  )}

                  <div className="flex items-center justify-between">
                    <span className="text-[10px] font-mono text-[#7A889E]">0{idx + 1}</span>
                    <Icon className={`w-3.5 h-3.5 ${node.active ? "text-[#D4AF37]" : "text-[#38BDF8]"}`} />
                  </div>

                  <div>
                    <div className="text-xs font-bold text-white font-mono leading-tight mb-0.5">
                      {node.label}
                    </div>
                    <div className="text-[10px] text-[#7A889E] font-mono">
                      {node.sub}
                    </div>
                  </div>
                </motion.div>
              );
            })}
          </div>

          {/* Bottom Console Status Line & Legend */}
          <div className="pt-4 border-t border-[#182030] flex flex-col sm:flex-row items-center justify-between gap-4 text-xs font-mono text-[#8C9BB0]">
            <div className="flex items-center gap-4">
              <span className="flex items-center gap-1.5">
                <span className="w-2 h-2 rounded-full bg-[#D4AF37]" />
                <span className="text-white">LOV Mapping Active</span>
              </span>
              <span className="flex items-center gap-1.5">
                <span className="w-2 h-2 rounded-full bg-[#4ADE80]" />
                <span>Deterministic UOM</span>
              </span>
              <span className="flex items-center gap-1.5">
                <span className="w-2 h-2 rounded-full bg-[#38BDF8]" />
                <span>Evidence Citations</span>
              </span>
            </div>

            <div className="text-[#7A889E]">
              Status: <span className="text-[#4ADE80]">All 6 Controlled Master Tables Online</span>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
