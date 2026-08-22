import { Database, Search, Layers, ShieldCheck, Sliders, CheckCircle2 } from "lucide-react";

export function HowItWorks() {
  const steps = [
    {
      num: "01",
      title: "Understand & Parse",
      desc: "Parse incomplete product strings and strip synthetic placeholders ('-- Unbranded --', '-') into deterministic hints.",
      icon: Database,
    },
    {
      num: "02",
      title: "Resolve Entities",
      desc: "Match manufacturer codes and brand identities across 83 master catalog directories using 5-tier fuzzy & alias resolution.",
      icon: Search,
    },
    {
      num: "03",
      title: "Enrich with Evidence",
      desc: "Retrieve domain-locked technical specification documents from manufacturer domains, citing traceable engineering facts.",
      icon: ShieldCheck,
    },
    {
      num: "04",
      title: "Refine Attributes",
      desc: "Apply 100% deterministic UOM standards, fraction-to-decimal conversions, and casing standards with zero LLM drift.",
      icon: Sliders,
    },
    {
      num: "05",
      title: "Validate Assertions",
      desc: "Verify against controlled category vocabularies (LOVs) and cross-examine marketing text against structured facts.",
      icon: Layers,
    },
    {
      num: "06",
      title: "Commerce Ready",
      desc: "Generate formula-compliant product titles and character-bounded descriptions ready for distributor catalog release.",
      icon: CheckCircle2,
    },
  ];

  return (
    <section id="how-it-works" className="pt-10 pb-16 scroll-mt-24">
      <div className="max-w-6xl mx-auto px-4 sm:px-6">
        <div className="text-center max-w-2xl mx-auto mb-12">
          <span className="text-xs font-bold tracking-widest uppercase text-gold-dark mb-2 block">
            System Mechanics
          </span>
          <h2 className="text-3xl sm:text-4xl font-extrabold text-ink-primary tracking-tight">
            How RefineIQ Works
          </h2>
          <p className="text-sm text-ink-secondary mt-3 leading-relaxed">
            A controlled, multi-stage architecture engineered to prevent hallucinations while maximizing catalog automation throughput.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
          {steps.map((step) => {
            const Icon = step.icon;
            return (
              <div
                key={step.num}
                className="p-7 rounded-3xl bg-white border border-warm-border hover:border-gold-border hover:shadow-card transition-all flex flex-col justify-between gap-4 group"
              >
                <div className="flex items-center justify-between">
                  <span className="text-xs font-mono font-bold text-gold-dark px-2.5 py-1 rounded-full bg-gold-soft border border-gold-border">
                    {step.num}
                  </span>
                  <div className="p-2.5 rounded-xl bg-cream-muted text-ink-primary group-hover:bg-gold group-hover:text-white transition-colors">
                    <Icon className="w-4 h-4" />
                  </div>
                </div>

                <div>
                  <h3 className="text-base font-bold text-ink-primary mb-1.5">
                    {step.title}
                  </h3>
                  <p className="text-xs text-ink-secondary leading-relaxed">
                    {step.desc}
                  </p>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </section>
  );
}
