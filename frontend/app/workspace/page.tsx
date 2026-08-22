"use client";

import { useState, useEffect, Suspense } from "react";
import { useSearchParams } from "next/navigation";
import { fetchPresets, enrichProduct } from "@/lib/api";
import {
  PresetItem,
  ProductInputRow,
  EnrichmentResponse,
  ExtractedAttributeValue,
} from "@/lib/types";
import { WorkspaceStepper } from "@/components/workspace/WorkspaceStepper";
import { PresetSelector } from "@/components/workspace/PresetSelector";
import { InputStage } from "@/components/workspace/InputStage";
import { UnderstandStage } from "@/components/workspace/UnderstandStage";
import { EvidenceStage } from "@/components/evidence/EvidenceStage";
import { RefineStage } from "@/components/workspace/RefineStage";
import { ValidationStage } from "@/components/validation/ValidationStage";
import { ReadyStage } from "@/components/workspace/ReadyStage";
import { AttributeInspector } from "@/components/attributes/AttributeInspector";
import { ProcessingOverlay } from "@/components/workspace/ProcessingOverlay";
import { ArrowLeft, ArrowRight, RefreshCw } from "lucide-react";

function WorkspaceContent() {
  const searchParams = useSearchParams();
  const [presets, setPresets] = useState<PresetItem[]>([]);
  const [selectedPresetId, setSelectedPresetId] = useState<string>("preset_1");
  const [currentStage, setCurrentStage] = useState<number>(1);
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [enrichmentData, setEnrichmentData] = useState<EnrichmentResponse | null>(null);

  // Form State
  const [inputData, setInputData] = useState<ProductInputRow>({
    Mfg_Part_Num: searchParams.get("mpn") || "C5807",
    Part_Desc:
      searchParams.get("desc") ||
      "NIBCO C5807 1/2 in Copper Wrot Solder Pressure 90-Degree Elbow Fitting",
    Part_Manuf: searchParams.get("mfr") || "NIBCO Inc (5807)",
    DIB_Brand: "NIBCO",
  });

  // Attribute Inspector Modal State
  const [modalAttrKey, setModalAttrKey] = useState<string | null>(null);
  const [modalAttrValue, setModalAttrValue] = useState<ExtractedAttributeValue | null>(null);

  useEffect(() => {
    async function load() {
      try {
        const p = await fetchPresets();
        setPresets(p);
        if (p.length > 0 && !searchParams.get("mpn")) {
          setSelectedPresetId(p[0].id);
          setInputData(p[0].row);
        }
      } catch (err) {
        console.error("Failed to load presets:", err);
      }
    }
    load();
  }, [searchParams]);

  // Initial Enrichment on Mount
  useEffect(() => {
    handleAnalyze();
  }, []);

  const handleAnalyze = async () => {
    setIsLoading(true);
    try {
      const data = await enrichProduct(inputData);
      setEnrichmentData(data);
    } catch (err) {
      console.error("Enrichment failed:", err);
    } finally {
      setIsLoading(false);
    }
  };

  const handleSelectPreset = (preset: PresetItem) => {
    setSelectedPresetId(preset.id);
    setInputData(preset.row);
    setIsLoading(true);
    enrichProduct(preset.row)
      .then((data) => setEnrichmentData(data))
      .catch((err) => console.error(err))
      .finally(() => setIsLoading(false));
  };

  const handleInputChange = (key: keyof ProductInputRow, value: string) => {
    setInputData((prev) => ({ ...prev, [key]: value }));
  };

  const handleInspectWhy = (key: string, attr: ExtractedAttributeValue) => {
    setModalAttrKey(key);
    setModalAttrValue(attr);
  };

  return (
    <div className="max-w-6xl mx-auto w-full px-4 sm:px-6 py-10 space-y-8">
      {/* Header */}
      <div className="space-y-1">
        <span className="text-xs font-bold uppercase tracking-widest text-accent-cyan block">
          Progressive Product Intelligence Console
        </span>
        <h1 className="text-2xl sm:text-4xl font-extrabold text-text-primary tracking-tight">
          Product Enrichment Workspace
        </h1>
        <p className="text-xs text-text-muted mt-1">
          Progressive disclosure workspace transforming raw catalogue data into commerce-ready product intelligence.
        </p>
      </div>

      {/* Stepper Navigation */}
      <WorkspaceStepper
        currentStage={currentStage}
        onSelectStage={setCurrentStage}
        isEnriched={Boolean(enrichmentData)}
      />

      {/* Main Workspace Card */}
      <div className="p-6 sm:p-10 rounded-3xl bg-bg-surface/90 border border-border-subtle backdrop-blur-xl shadow-[0_25px_60px_rgba(0,0,0,0.6)] space-y-8">
        {/* Preset Selector */}
        <PresetSelector
          presets={presets}
          selectedId={selectedPresetId}
          onSelectPreset={handleSelectPreset}
        />

        {/* Stage 1: Input */}
        {currentStage === 1 && (
          <InputStage
            inputData={inputData}
            onChangeInput={handleInputChange}
            onAnalyze={handleAnalyze}
            isLoading={isLoading}
          />
        )}

        {/* Stage 2: Understand */}
        {currentStage === 2 && enrichmentData && (
          <UnderstandStage
            data={enrichmentData}
            onInspectWhy={handleInspectWhy}
          />
        )}

        {/* Stage 3: Evidence */}
        {currentStage === 3 && enrichmentData && (
          <EvidenceStage evidence={enrichmentData.pipeline_details.evidence} />
        )}

        {/* Stage 4: Refine */}
        {currentStage === 4 && enrichmentData && (
          <RefineStage
            attributes={enrichmentData.pipeline_details.extracted_attributes}
          />
        )}

        {/* Stage 5: Validate */}
        {currentStage === 5 && enrichmentData && (
          <ValidationStage
            qualityScore={enrichmentData.quality_score}
            status={enrichmentData.enrichment_status}
            reasons={enrichmentData.reasons}
            structuredErrors={enrichmentData.structured_errors}
            breakdown={enrichmentData.quality_breakdown}
          />
        )}

        {/* Stage 6: Ready */}
        {currentStage === 6 && enrichmentData && (
          <ReadyStage
            record={enrichmentData.enriched_record}
            qualityScore={enrichmentData.quality_score}
          />
        )}

        {/* Stage Navigation Footer */}
        <div className="pt-6 border-t border-border-subtle flex items-center justify-between">
          <button
            onClick={() => setCurrentStage((prev) => Math.max(1, prev - 1))}
            disabled={currentStage === 1}
            className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl text-xs font-semibold text-text-secondary hover:text-text-primary bg-white/[0.03] border border-border-subtle disabled:opacity-25 disabled:pointer-events-none transition-all cursor-pointer"
          >
            <ArrowLeft className="w-4 h-4" />
            <span>Previous Stage</span>
          </button>

          <div className="flex items-center gap-3">
            {currentStage < 6 ? (
              <button
                onClick={() => setCurrentStage((prev) => Math.min(6, prev + 1))}
                className="inline-flex items-center gap-2 px-6 py-2.5 rounded-xl text-xs font-bold text-white bg-sky-600 border border-sky-400/40 hover:bg-sky-500 shadow-[0_0_20px_rgba(2,132,199,0.4)] transition-all cursor-pointer hover:scale-[1.02]"
              >
                <span>Next Stage</span>
                <ArrowRight className="w-4 h-4" />
              </button>
            ) : (
              <button
                onClick={() => setCurrentStage(1)}
                className="inline-flex items-center gap-2 px-6 py-2.5 rounded-xl text-xs font-bold text-accent-cyan bg-accent-cyan/10 border border-accent-cyan/30 hover:bg-accent-cyan/20 transition-all cursor-pointer"
              >
                <span>Start New Product</span>
              </button>
            )}
          </div>
        </div>
      </div>

      {/* Attribute Inspector "Why this value?" Modal */}
      <AttributeInspector
        attrKey={modalAttrKey}
        attr={modalAttrValue}
        onClose={() => {
          setModalAttrKey(null);
          setModalAttrValue(null);
        }}
      />

      {/* Processing Animation Overlay */}
      <ProcessingOverlay isLoading={isLoading} />
    </div>
  );
}

export default function WorkspacePage() {
  return (
    <Suspense
      fallback={
        <div className="p-16 text-center text-xs text-text-muted">
          <RefreshCw className="w-8 h-8 text-accent-cyan animate-spin mx-auto mb-3" />
          <span>Loading Workspace...</span>
        </div>
      }
    >
      <WorkspaceContent />
    </Suspense>
  );
}
