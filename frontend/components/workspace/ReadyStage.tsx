"use client";

import { EnrichedRecordFlat } from "@/lib/types";
import { ProductResultCard } from "@/components/product/ProductResultCard";
import { GeneratedContentTabs } from "@/components/product/GeneratedContentTabs";

interface ReadyStageProps {
  record: EnrichedRecordFlat;
  qualityScore: number;
}

export function ReadyStage({ record, qualityScore }: ReadyStageProps) {
  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 items-start">
        <ProductResultCard record={record} qualityScore={qualityScore} />
        <GeneratedContentTabs record={record} />
      </div>
    </div>
  );
}
