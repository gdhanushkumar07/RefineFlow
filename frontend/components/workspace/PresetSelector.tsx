"use client";

import { PresetItem } from "@/lib/types";

interface PresetSelectorProps {
  presets: PresetItem[];
  selectedId: string;
  onSelectPreset: (preset: PresetItem) => void;
}

export function PresetSelector({
  presets,
  selectedId,
  onSelectPreset,
}: PresetSelectorProps) {
  return (
    <div className="flex items-center gap-2.5 overflow-x-auto pb-2 sm:pb-0">
      <span className="text-[11px] font-bold uppercase tracking-widest text-ink-muted shrink-0">
        Demo Presets:
      </span>
      <div className="flex items-center gap-2">
        {presets.map((preset) => {
          const isSelected = selectedId === preset.id;
          return (
            <button
              key={preset.id}
              onClick={() => onSelectPreset(preset)}
              className={`px-3.5 py-1.5 rounded-full text-xs font-semibold flex items-center gap-2 transition-all whitespace-nowrap cursor-pointer ${
                isSelected
                  ? "bg-gold-soft border border-gold-border text-gold-dark font-bold shadow-xs"
                  : "bg-white border border-warm-border text-ink-secondary hover:bg-cream-surface hover:text-ink-primary"
              }`}
            >
              <span className="text-[9px] font-mono font-bold px-1.5 py-0.5 rounded bg-black/5 text-ink-primary">
                {preset.tag}
              </span>
              <span>{preset.name}</span>
            </button>
          );
        })}
      </div>
    </div>
  );
}
