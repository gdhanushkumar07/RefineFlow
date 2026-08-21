import { Search, Database, Layers, ShieldAlert, Sliders, CheckCircle2 } from "lucide-react";

export function HowItWorks() {
  const steps = [
    {
      num: "01",
      title: "Token Parse & Clean",
      desc: "Strips synthetic null placeholders ('-- Unbranded --', '-') and extracts candidate dimensions, materials, and fitting types.",
      icon: Database,
    },
    {
      num: "02",
      title: "5-Tier Entity Resolution",
      desc: "Resolves manufacturers and brands against 83 master entities via exact, normalized, RapidFuzz, and alias matching.",
      icon: Search,
    },
    {
      num: "03",
      title: "Constrained Classification",
      desc: "Retrieves top catalog classpaths and forces strict validation against master industrial taxonomy domains.",
      icon: Layers,
    },
    {
      num: "04",
      title: "Domain-Locked Evidence",
      desc: "Retrieves manufacturer technical specification sheets and attaches traceable citations, rejecting unverified marketplace scrapers.",
      icon: ShieldAlert,
    },
    {
      num: "05",
      title: "Deterministic Normalizer",
      desc: "Applies 100% deterministic UOM standards, fraction-to-decimal converters ('0.5 in' -> '1/2 in'), and casing rules without LLM drift.",
      icon: Sliders,
    },
    {
      num: "06",
      title: "6-Factor Validation & Quality",
      desc: "Evaluates completeness, LOV compliance, formatting, and claim consistency before routing to catalog release or review queue.",
      icon: CheckCircle2,
    },
  ];

  return (
    <section id="how-it-works" className="pt-8 pb-16 scroll-mt-20">
      <div className="max-w-6xl mx-auto px-4 sm:px-6">
        <div className="text-center max-w-2xl mx-auto mb-12">
          <span className="text-xs font-bold tracking-widest uppercase text-accent-cyan mb-2 block">
            System Mechanics
          </span>
          <h2 className="text-3xl sm:text-4xl font-extrabold text-text-primary tracking-tight">
            How RefineIQ Works
          </h2>
          <p className="text-sm text-text-secondary mt-3">
            A controlled, multi-stage architecture engineered to prevent hallucinations while maximizing catalog automation throughput.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {steps.map((step) => {
            const Icon = step.icon;
            return (
              <div
                key={step.num}
                className="p-6 rounded-2xl bg-bg-surface/60 border border-border-subtle hover:border-accent-cyan/40 hover:bg-bg-surface transition-all group"
              >
                <div className="flex items-center justify-between mb-4">
                  <span className="text-xs font-mono font-bold text-accent-cyan">
                    {step.num}
                  </span>
                  <div className="p-2 rounded-lg bg-accent-cyan/10 text-accent-cyan group-hover:scale-110 transition-transform">
                    <Icon className="w-4 h-4" />
                  </div>
                </div>

                <h3 className="text-base font-bold text-text-primary mb-2">
                  {step.title}
                </h3>
                <p className="text-xs text-text-secondary leading-relaxed">
                  {step.desc}
                </p>
              </div>
            );
          })}
        </div>
      </div>
    </section>
  );
}
