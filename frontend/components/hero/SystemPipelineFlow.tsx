"use client";

import { motion } from "framer-motion";
import { ArrowRight, Database, Search, ShieldCheck, Cpu, Sliders, CheckCircle2 } from "lucide-react";
import Link from "next/link";

export function SystemPipelineFlow() {
  const steps = [
    {
      num: "01",
      title: "Raw Input",
      desc: "Cleans synthetic nulls & placeholders",
      icon: Database,
      tag: "CLEAN",
    },
    {
      num: "02",
      title: "5-Tier Resolve",
      desc: "Matches canonical master entities",
      icon: Search,
      tag: "ENTITIES",
    },
    {
      num: "03",
      title: "Classification",
      desc: "Enforces strict catalog taxonomy",
      icon: Cpu,
      tag: "TAXONOMY",
    },
    {
      num: "04",
      title: "Evidence RAG",
      desc: "Manufacturer domain spec citations",
      icon: ShieldCheck,
      tag: "EVIDENCE",
    },
    {
      num: "05",
      title: "Normalizer",
      desc: "100% deterministic fractions & UOM",
      icon: Sliders,
      tag: "STANDARDS",
    },
    {
      num: "06",
      title: "Commerce Ready",
      desc: "6-factor score & formula descriptions",
      icon: CheckCircle2,
      tag: "VERIFIED",
    },
  ];

  return (
    <div className="w-full max-w-5xl mx-auto mt-8 p-6 sm:p-8 rounded-2xl bg-bg-surface/80 border border-border-subtle backdrop-blur-xl relative overflow-hidden shadow-[0_20px_60px_rgba(0,0,0,0.6)]">
      <div className="absolute top-0 left-1/4 right-1/4 h-[1px] bg-gradient-to-r from-transparent via-accent-cyan to-transparent" />
      
      <div className="flex items-center justify-between mb-6 pb-4 border-b border-border-subtle">
        <div className="flex items-center gap-2.5">
          <div className="w-2 h-2 rounded-full bg-accent-emerald shadow-[0_0_8px_#10b981]" />
          <span className="text-xs font-bold tracking-wider uppercase text-text-secondary">
            System Architecture Flow
          </span>
        </div>
        <Link
          href="/workspace"
          className="text-xs font-semibold text-accent-sky hover:text-white flex items-center gap-1 transition-colors"
        >
          <span>Open Interactive Workspace</span>
          <ArrowRight className="w-3.5 h-3.5" />
        </Link>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3">
        {steps.map((s, idx) => {
          const Icon = s.icon;
          return (
            <motion.div
              key={s.num}
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: idx * 0.08 }}
              className="p-3.5 rounded-xl bg-white/[0.02] border border-border-subtle hover:border-accent-cyan/40 hover:bg-accent-cyan/[0.04] transition-all flex flex-col justify-between gap-3 group"
            >
              <div className="flex items-center justify-between">
                <span className="text-[10px] font-bold font-mono text-accent-cyan">
                  {s.num}
                </span>
                <span className="text-[9px] font-bold tracking-wider px-1.5 py-0.5 rounded bg-white/[0.05] text-text-muted group-hover:text-accent-sky">
                  {s.tag}
                </span>
              </div>

              <div>
                <div className="flex items-center gap-1.5 text-xs font-bold text-text-primary mb-1">
                  <Icon className="w-3.5 h-3.5 text-accent-sky shrink-0" />
                  <span>{s.title}</span>
                </div>
                <p className="text-[11px] text-text-muted leading-relaxed">
                  {s.desc}
                </p>
              </div>
            </motion.div>
          );
        })}
      </div>
    </div>
  );
}
