export function Footer() {
  return (
    <footer className="border-t border-warm-border bg-[#EFEBE3]/60 py-10 px-4 sm:px-6 lg:px-8 mt-auto">
      <div className="max-w-6xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-ink-secondary">
        <div className="flex items-center gap-2">
          <span className="font-extrabold text-ink-primary">RefineIQ</span>
          <span>•</span>
          <span>Industrial Product Intelligence</span>
          <span>•</span>
          <span>Built for UniHack 2026</span>
        </div>
        <div className="flex items-center gap-4 font-mono text-[11px] text-ink-muted">
          <span className="text-accent-emerald font-semibold">100% Deterministic Standards</span>
          <span>•</span>
          <span>Evidence-Backed RAG</span>
          <span>•</span>
          <span>Zero Fabrication</span>
        </div>
      </div>
    </footer>
  );
}
