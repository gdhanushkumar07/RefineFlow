"use client";

import Link from "next/link";
import { ArrowRight, BarChart3, Sparkles } from "lucide-react";
import { SystemPipelineFlow } from "./SystemPipelineFlow";

export function Hero() {
  return (
    <section className="relative pt-12 pb-10 flex flex-col items-center text-center px-4 sm:px-6">
      {/* Eyebrow */}
      <div className="inline-flex items-center gap-2 px-3.5 py-1 rounded-full bg-gold-soft border border-gold-border text-gold-dark text-xs font-bold tracking-widest uppercase mb-6">
        <Sparkles className="w-3.5 h-3.5" />
        <span>Industrial Product Intelligence</span>
      </div>

      {/* Main Headline with Serif Italic Accent */}
      <h1 className="text-4xl sm:text-6xl lg:text-7xl font-extrabold tracking-tight text-ink-primary max-w-5xl leading-[1.12] mb-6">
        <span>From Raw Catalogue Data To </span>
        <span className="font-serif-italic text-gold block sm:inline font-normal">
          trusted product intelligence.
        </span>
      </h1>

      {/* Supporting Text */}
      <p className="text-base sm:text-lg text-ink-secondary max-w-2xl font-normal leading-relaxed mb-8">
        Transform incomplete industrial product information into standardized,
        evidence-backed, and validated product records ready for commerce.
      </p>

      {/* Action Buttons */}
      <div className="flex flex-col sm:flex-row items-center gap-3 sm:gap-4 mb-4">
        <Link
          href="/workspace"
          className="w-full sm:w-auto inline-flex items-center justify-center gap-2 px-7 py-3 rounded-full text-xs font-bold text-white bg-ink-primary hover:bg-black shadow-card hover:scale-[1.02] transition-all cursor-pointer"
        >
          <span>Enrich a Product</span>
          <ArrowRight className="w-4 h-4" />
        </Link>

        <Link
          href="/evaluation"
          className="w-full sm:w-auto inline-flex items-center justify-center gap-2 px-7 py-3 rounded-full text-xs font-bold text-ink-primary bg-white border border-warm-border hover:bg-cream-surface hover:border-ink-muted shadow-subtle transition-all cursor-pointer"
        >
          <BarChart3 className="w-4 h-4 text-gold-dark" />
          <span>Explore 200-Item Evaluation</span>
        </Link>
      </div>

      {/* Clean Light Supporting Visual */}
      <SystemPipelineFlow />
    </section>
  );
}
