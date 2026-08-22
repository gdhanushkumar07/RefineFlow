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
    <div className="w-full bg-white border border-warm-border rounded-full p-1.5 flex items-center justify-between overflow-x-auto gap-1 shadow-xs">
      {stages.map((stage, idx) => {
        const isActive = currentStage === stage.num;
        const isDone = isEnriched && stage.num < currentStage;

        return (
          <div key={stage.num} className="flex items-center flex-1 min-w-[110px]">
            <button
              onClick={() => onSelectStage(stage.num)}
              className={`w-full py-2 px-3 rounded-full text-xs font-semibold transition-all flex items-center justify-center gap-1.5 cursor-pointer ${
                isActive
                  ? "bg-ink-primary text-white shadow-sm font-bold"
                  : isDone
                  ? "text-accent-emerald hover:bg-cream-surface font-semibold"
                  : "text-ink-secondary hover:text-ink-primary hover:bg-cream-surface"
              }`}
            >
              {isDone && <CheckCircle2 className="w-3.5 h-3.5 shrink-0 text-accent-emerald" />}
              <span>{stage.label}</span>
            </button>
            {idx < stages.length - 1 && (
              <ChevronRight className="w-3.5 h-3.5 text-warm-border shrink-0 mx-1 hidden sm:block" />
            )}
          </div>
        );
      })}
    </div>
  );
}
