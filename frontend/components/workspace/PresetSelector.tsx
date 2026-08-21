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
    <div className="flex items-center gap-2 overflow-x-auto pb-2 sm:pb-0">
      <span className="text-[11px] font-bold uppercase tracking-wider text-text-muted shrink-0">
        Demo Presets:
      </span>
      <div className="flex items-center gap-2">
        {presets.map((preset) => {
          const isSelected = selectedId === preset.id;
          return (
            <button
              key={preset.id}
              onClick={() => onSelectPreset(preset)}
              className={`px-3 py-1.5 rounded-full text-xs font-semibold flex items-center gap-1.5 transition-all whitespace-nowrap ${
                isSelected
                  ? "bg-accent-cyan/15 border border-accent-cyan/40 text-accent-cyan shadow-[0_0_12px_rgba(6,182,212,0.2)]"
                  : "bg-white/[0.03] border border-border-subtle text-text-secondary hover:bg-white/[0.06] hover:text-text-primary"
              }`}
            >
              <span className="text-[9px] font-mono font-bold px-1.5 py-0.5 rounded bg-white/10">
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
