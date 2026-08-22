"use client";

import { motion } from "framer-motion";
import { ArrowRight, Database, Search, Cpu, ShieldCheck, Sliders, CheckCircle2 } from "lucide-react";
import Link from "next/link";

export function SystemPipelineFlow() {
  const steps = [
    {
      num: "01",
      title: "Raw Input",
      desc: "Strips synthetic nulls & placeholders",
      icon: Database,
      tag: "RAW",
    },
    {
      num: "02",
      title: "5-Tier Resolve",
      desc: "Matches master mfrs & brands",
      icon: Search,
      tag: "ENTITIES",
    },
    {
      num: "03",
      title: "Classify",
      desc: "Strict catalog classpath domain",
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
      tag: "REFINE",
    },
    {
      num: "06",
      title: "Commerce Ready",
      desc: "6-factor score & formula descriptions",
      icon: CheckCircle2,
      tag: "READY",
    },
  ];

  return (
    <div className="w-full max-w-5xl mx-auto mt-10 p-6 sm:p-8 rounded-3xl bg-white border border-warm-border shadow-card relative">
      <div className="flex items-center justify-between mb-6 pb-4 border-b border-warm-subtle">
        <div className="flex items-center gap-2">
          <div className="w-2 h-2 rounded-full bg-accent-emerald" />
          <span className="text-[11px] font-bold tracking-widest uppercase text-ink-muted">
            End-To-End Product Intelligence Flow
          </span>
        </div>
        <Link
          href="/workspace"
          className="text-xs font-semibold text-gold-dark hover:text-ink-primary flex items-center gap-1 transition-colors"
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
              initial={{ opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: idx * 0.06 }}
              className="p-4 rounded-2xl bg-cream-surface border border-warm-subtle hover:border-gold-border hover:bg-white transition-all flex flex-col justify-between gap-3 text-left group shadow-xs"
            >
              <div className="flex items-center justify-between">
                <span className="text-[11px] font-mono font-bold text-gold-dark">
                  {s.num}
                </span>
                <span className="text-[9px] font-bold tracking-wider uppercase px-1.5 py-0.5 rounded bg-white text-ink-muted border border-warm-border group-hover:text-gold-dark group-hover:border-gold-border">
                  {s.tag}
                </span>
              </div>

              <div>
                <div className="flex items-center gap-1.5 text-xs font-bold text-ink-primary mb-1">
                  <Icon className="w-3.5 h-3.5 text-gold-dark shrink-0" />
                  <span>{s.title}</span>
                </div>
                <p className="text-[11px] text-ink-muted leading-relaxed">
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
