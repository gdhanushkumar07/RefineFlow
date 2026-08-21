"use client";

import { CheckCircle2, ChevronRight } from "lucide-react";

interface WorkspaceStepperProps {
  currentStage: number;
  onSelectStage: (stage: number) => void;
  isEnriched: boolean;
}

export function WorkspaceStepper({
  currentStage,
  onSelectStage,
  isEnriched,
}: WorkspaceStepperProps) {
  const stages = [
    { num: 1, label: "01 Input" },
    { num: 2, label: "02 Understand" },
    { num: 3, label: "03 Evidence" },
    { num: 4, label: "04 Refine" },
    { num: 5, label: "05 Validate" },
    { num: 6, label: "06 Ready" },
  ];

  return (
    <div className="w-full bg-bg-surface/90 border border-border-subtle rounded-xl p-1.5 flex items-center justify-between overflow-x-auto gap-1">
      {stages.map((stage, idx) => {
        const isActive = currentStage === stage.num;
        const isDone = isEnriched && stage.num < currentStage;

        return (
          <div key={stage.num} className="flex items-center flex-1 min-w-[120px]">
            <button
              onClick={() => onSelectStage(stage.num)}
              className={`w-full py-2 px-3 rounded-lg text-xs font-bold transition-all flex items-center justify-center gap-1.5 ${
                isActive
                  ? "bg-accent-cyan/15 text-accent-cyan border border-accent-cyan/30 shadow-[0_0_15px_rgba(6,182,212,0.15)]"
                  : isDone
                  ? "text-accent-emerald hover:bg-white/[0.03]"
                  : "text-text-muted hover:text-text-secondary hover:bg-white/[0.02]"
              }`}
            >
              {isDone && <CheckCircle2 className="w-3.5 h-3.5 shrink-0" />}
              <span>{stage.label}</span>
            </button>
            {idx < stages.length - 1 && (
              <ChevronRight className="w-3.5 h-3.5 text-white/10 shrink-0 mx-1 hidden sm:block" />
            )}
          </div>
        );
      })}
    </div>
  );
}
