"use client";

import Link from "next/link";
import { Sparkles, BarChart3, ArrowRight, ShieldCheck } from "lucide-react";
import { SystemPipelineFlow } from "./SystemPipelineFlow";

export function Hero() {
  return (
    <section className="relative pt-16 pb-12 flex flex-col items-center text-center px-4 sm:px-6">
      {/* Glow Backdrops */}
      <div className="absolute top-0 left-1/2 -translate-x-1/2 w-[700px] h-[350px] bg-accent-cyan/10 blur-[120px] rounded-full pointer-events-none -z-10" />

      {/* Pill Badge */}
      <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-accent-cyan/10 border border-accent-cyan/25 text-accent-cyan text-xs font-bold tracking-wide uppercase mb-6 animate-pulse">
        <Sparkles className="w-3.5 h-3.5" />
        <span>Evidence-Backed Product Intelligence</span>
      </div>

      {/* Hero Headline */}
      <h1 className="text-4xl sm:text-6xl lg:text-7xl font-extrabold tracking-tight max-w-5xl leading-[1.08] mb-6">
        <span className="text-gradient">From Raw Catalogue Data</span>
        <br />
        <span className="text-gradient-cyan">To Trusted Product Intelligence</span>
      </h1>

      {/* Subtitle */}
      <p className="text-base sm:text-lg text-text-secondary max-w-2xl font-normal leading-relaxed mb-8">
        Transform messy, incomplete industrial product data into standardized,
        evidence-backed, and validated product records ready for commerce.
      </p>

      {/* CTAs */}
      <div className="flex flex-col sm:flex-row items-center gap-3 sm:gap-4 mb-4">
        <Link
          href="/workspace"
          className="w-full sm:w-auto inline-flex items-center justify-center gap-2 px-6 py-3 rounded-lg text-sm font-bold text-white bg-sky-600 border border-sky-400/40 hover:bg-sky-500 shadow-[0_0_25px_rgba(2,132,199,0.45)] hover:scale-[1.02] transition-all"
        >
          <Sparkles className="w-4 h-4" />
          <span>Enrich a Product</span>
          <ArrowRight className="w-4 h-4" />
        </Link>

        <Link
          href="/evaluation"
          className="w-full sm:w-auto inline-flex items-center justify-center gap-2 px-6 py-3 rounded-lg text-sm font-semibold text-text-primary bg-white/[0.04] border border-border-subtle hover:bg-white/[0.08] hover:border-white/20 transition-all"
        >
          <BarChart3 className="w-4 h-4 text-accent-cyan" />
          <span>Explore 200-Item Evaluation</span>
        </Link>
      </div>

      {/* Architecture Visual */}
      <SystemPipelineFlow />
    </section>
  );
}
