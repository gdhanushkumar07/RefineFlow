export function Footer() {
  return (
    <footer className="border-t border-border-subtle bg-bg-base/60 py-8 px-4 sm:px-6 lg:px-8 mt-auto">
      <div className="max-w-7xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-text-muted">
        <div className="flex items-center gap-2">
          <span className="font-bold text-text-secondary">RefineIQ</span>
          <span>•</span>
          <span>Industrial Product Intelligence</span>
          <span>•</span>
          <span>Built for UniHack 2026</span>
        </div>
        <div className="flex items-center gap-4 font-mono text-[11px]">
          <span className="text-accent-emerald">100% Deterministic Standards</span>
          <span>•</span>
          <span>Evidence-Backed RAG</span>
          <span>•</span>
          <span>Zero Fabrication</span>
        </div>
      </div>
    </footer>
  );
}
