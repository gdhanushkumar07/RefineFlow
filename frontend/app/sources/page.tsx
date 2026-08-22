"use client";

import { useState, useEffect } from "react";
import {
  fetchDatasets,
  fetchReferences,
  uploadDatasetFile,
  fetchDatasetPreview,
  updateDatasetMapping,
  getExportCsvUrl,
} from "@/lib/api";
import {
  DatasetMetadata,
  ReferenceItem,
  DatasetPreviewResponse,
  ColumnMapping,
} from "@/lib/types";
import { useRouter } from "next/navigation";
import {
  Database,
  UploadCloud,
  FileSpreadsheet,
  Layers,
  CheckCircle2,
  AlertCircle,
  ExternalLink,
  RefreshCw,
  Search,
  Eye,
  ArrowRight,
  Sliders,
  Sparkles,
  Download,
} from "lucide-react";

export default function DataSourcesPage() {
  const router = useRouter();
  const [datasets, setDatasets] = useState<DatasetMetadata[]>([]);
  const [references, setReferences] = useState<ReferenceItem[]>([]);
  const [isLoading, setIsLoading] = useState<boolean>(true);

  // Upload State
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [customName, setCustomName] = useState<string>("");
  const [sheetName, setSheetName] = useState<string>("");
  const [isUploading, setIsUploading] = useState<boolean>(false);
  const [uploadMessage, setUploadMessage] = useState<{ type: "success" | "error"; text: string } | null>(null);

  // Preview & Mapping Modal State
  const [previewData, setPreviewData] = useState<DatasetPreviewResponse | null>(null);
  const [editingMapping, setEditingMapping] = useState<ColumnMapping>({});
  const [isSavingMapping, setIsSavingMapping] = useState<boolean>(false);

  useEffect(() => {
    loadAll();
  }, []);

  const loadAll = async () => {
    setIsLoading(true);
    try {
      const [dsRes, refRes] = await Promise.all([fetchDatasets(), fetchReferences()]);
      setDatasets(dsRes.datasets);
      setReferences(refRes.references);
    } catch (err) {
      console.error("Failed to load data sources:", err);
    } finally {
      setIsLoading(false);
    }
  };

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedFile) return;

    setIsUploading(true);
    setUploadMessage(null);

    const formData = new FormData();
    formData.append("file", selectedFile);
    if (customName.trim()) formData.append("custom_name", customName.trim());
    if (sheetName.trim()) formData.append("sheet_name", sheetName.trim());

    try {
      const res = await uploadDatasetFile(formData);
      setUploadMessage({ type: "success", text: res.message });
      setSelectedFile(null);
      setCustomName("");
      setSheetName("");
      loadAll();
    } catch (err: any) {
      setUploadMessage({ type: "error", text: err.message || "Failed to upload file." });
    } finally {
      setIsUploading(false);
    }
  };

  const handleOpenPreview = async (datasetId: string) => {
    try {
      const prev = await fetchDatasetPreview(datasetId, 5);
      setPreviewData(prev);
      setEditingMapping(prev.mapping || {});
    } catch (err) {
      console.error("Preview failed:", err);
    }
  };

  const handleSaveMapping = async () => {
    if (!previewData) return;
    setIsSavingMapping(true);
    try {
      await updateDatasetMapping(previewData.metadata.id, editingMapping);
      setUploadMessage({ type: "success", text: "Schema column mapping updated successfully." });
      setPreviewData(null);
      loadAll();
    } catch (err: any) {
      alert("Failed to update mapping: " + err.message);
    } finally {
      setIsSavingMapping(false);
    }
  };

  return (
    <div className="max-w-6xl mx-auto w-full px-4 sm:px-6 py-10 space-y-12">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div className="space-y-1">
          <span className="text-xs font-bold uppercase tracking-widest text-gold-dark block font-mono">
            DATA-SOURCE AGNOSTIC REGISTRY
          </span>
          <h1 className="text-3xl sm:text-4xl font-extrabold text-ink-primary tracking-tight">
            Data Sources &amp; Catalog Manager
          </h1>
          <p className="text-xs text-ink-secondary mt-1 max-w-2xl leading-relaxed">
            Manage product inputs, inspect auto-detected schemas, upload custom CSV/XLSX catalogs, and verify master reference registries.
          </p>
        </div>

        <button
          onClick={loadAll}
          disabled={isLoading}
          className="self-start sm:self-auto inline-flex items-center gap-2 px-5 py-2.5 rounded-full text-xs font-semibold text-ink-primary bg-white border border-warm-border hover:bg-cream-surface transition-all cursor-pointer shadow-xs"
        >
          <RefreshCw className={`w-3.5 h-3.5 ${isLoading ? "animate-spin" : ""}`} />
          <span>Refresh Sources</span>
        </button>
      </div>

      {/* Upload New Catalog Card */}
      <div className="p-7 sm:p-9 rounded-3xl bg-white border border-warm-border shadow-card space-y-6">
        <div className="flex items-center justify-between pb-4 border-b border-warm-subtle">
          <div className="flex items-center gap-3">
            <div className="p-2.5 rounded-2xl bg-gold-soft text-gold-dark border border-gold-border">
              <UploadCloud className="w-5 h-5" />
            </div>
            <div>
              <span className="text-[10px] font-bold font-mono tracking-widest uppercase text-gold-dark block">
                FILE INGESTION
              </span>
              <h3 className="text-sm font-bold text-ink-primary uppercase tracking-wider">
                Upload Custom Catalog (CSV / XLSX)
              </h3>
            </div>
          </div>
          <span className="text-xs font-mono text-ink-muted">Multi-Sheet XLSX &amp; CSV Supported</span>
        </div>

        <form onSubmit={handleUpload} className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {/* File Input */}
            <div className="space-y-1.5 md:col-span-1">
              <label className="text-xs font-bold uppercase tracking-wider text-ink-secondary">
                Select File
              </label>
              <input
                type="file"
                accept=".csv,.xlsx,.xls"
                onChange={(e) => {
                  if (e.target.files && e.target.files[0]) {
                    setSelectedFile(e.target.files[0]);
                    if (!customName) {
                      setCustomName(e.target.files[0].name.replace(/\.[^/.]+$/, ""));
                    }
                  }
                }}
                className="w-full text-xs text-ink-primary file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-xs file:font-semibold file:bg-cream-surface file:text-ink-primary hover:file:bg-cream-muted cursor-pointer border border-warm-border rounded-2xl p-2 bg-cream-surface"
              />
            </div>

            {/* Custom Name */}
            <div className="space-y-1.5 md:col-span-1">
              <label className="text-xs font-bold uppercase tracking-wider text-ink-secondary">
                Dataset Name
              </label>
              <input
                type="text"
                value={customName}
                onChange={(e) => setCustomName(e.target.value)}
                placeholder="e.g. Industrial Valve Catalog 2026"
                className="w-full bg-cream-surface border border-warm-border focus:border-gold-dark rounded-2xl px-4 py-2.5 text-xs text-ink-primary focus:outline-none shadow-xs"
              />
            </div>

            {/* Optional Sheet Name for XLSX */}
            <div className="space-y-1.5 md:col-span-1">
              <label className="text-xs font-bold uppercase tracking-wider text-ink-secondary">
                Sheet Name (Optional)
              </label>
              <input
                type="text"
                value={sheetName}
                onChange={(e) => setSheetName(e.target.value)}
                placeholder="Defaults to first sheet"
                className="w-full bg-cream-surface border border-warm-border focus:border-gold-dark rounded-2xl px-4 py-2.5 text-xs text-ink-primary focus:outline-none shadow-xs"
              />
            </div>
          </div>

          {/* Feedback message */}
          {uploadMessage && (
            <div
              className={`p-3.5 rounded-2xl text-xs font-mono flex items-center gap-2 ${
                uploadMessage.type === "success"
                  ? "bg-accent-emeraldBg border border-accent-emeraldBorder text-accent-emerald"
                  : "bg-accent-roseBg border border-accent-roseBorder text-accent-rose"
              }`}
            >
              {uploadMessage.type === "success" ? (
                <CheckCircle2 className="w-4 h-4 shrink-0" />
              ) : (
                <AlertCircle className="w-4 h-4 shrink-0" />
              )}
              <span>{uploadMessage.text}</span>
            </div>
          )}

          <div className="flex justify-end pt-2">
            <button
              type="submit"
              disabled={!selectedFile || isUploading}
              className="inline-flex items-center gap-2 px-6 py-2.5 rounded-full text-xs font-bold text-white bg-ink-primary hover:bg-black disabled:opacity-40 transition-all cursor-pointer shadow-sm hover:scale-[1.02]"
            >
              <Sparkles className="w-3.5 h-3.5 text-gold-light" />
              <span>{isUploading ? "Inspecting & Registering..." : "Upload & Inspect Dataset"}</span>
            </button>
          </div>
        </form>
      </div>

      {/* Product Input Datasets Section */}
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <span className="text-[10px] font-bold font-mono tracking-widest uppercase text-gold-dark block">
              AVAILABLE CATALOGS
            </span>
            <h2 className="text-xl font-extrabold text-ink-primary tracking-tight">
              Product Input Datasets ({datasets.length})
            </h2>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {datasets.map((ds) => {
            const mappedCount = Object.values(ds.recognized_mapping || {}).filter(Boolean).length;
            const confPct = Math.round((ds.schema_confidence || 0) * 100);

            return (
              <div
                key={ds.id}
                className="p-6 rounded-3xl bg-white border border-warm-border hover:border-gold-border hover:shadow-card transition-all flex flex-col justify-between gap-5 shadow-xs"
              >
                <div className="space-y-3">
                  <div className="flex items-center justify-between">
                    <span className="text-[10px] font-bold uppercase tracking-wider px-2.5 py-0.5 rounded-full bg-cream-muted text-ink-secondary border border-warm-subtle">
                      {ds.file_format} • {ds.detected_category}
                    </span>
                    <span
                      className={`text-[10px] font-bold uppercase tracking-wider px-2.5 py-0.5 rounded-full border ${
                        ds.has_ground_truth
                          ? "bg-accent-emeraldBg text-accent-emerald border-accent-emeraldBorder"
                          : "bg-gold-soft text-gold-dark border-gold-border"
                      }`}
                    >
                      {ds.has_ground_truth ? "Ground Truth Available" : "Quality / Validation Mode"}
                    </span>
                  </div>

                  <h3 className="text-base font-bold text-ink-primary leading-snug">
                    {ds.name}
                  </h3>

                  <div className="p-3.5 rounded-2xl bg-cream-surface border border-warm-border space-y-1.5 text-xs font-mono">
                    <div className="flex items-center justify-between text-ink-secondary">
                      <span>Total Products:</span>
                      <span className="font-bold text-ink-primary">{ds.total_rows.toLocaleString()} items</span>
                    </div>
                    <div className="flex items-center justify-between text-ink-secondary">
                      <span>Columns Detected:</span>
                      <span className="font-bold text-ink-primary">{ds.columns.length} columns</span>
                    </div>
                    <div className="flex items-center justify-between text-ink-secondary">
                      <span>Schema Confidence:</span>
                      <span className="font-bold text-accent-emerald">{confPct}% ({mappedCount}/4 core fields)</span>
                    </div>
                  </div>
                </div>

                {/* Card Actions */}
                <div className="space-y-2 pt-2 border-t border-warm-subtle">
                  <div className="flex items-center gap-2">
                    <button
                      onClick={() => handleOpenPreview(ds.id)}
                      className="flex-1 inline-flex items-center justify-center gap-1.5 px-3 py-2 rounded-full text-xs font-semibold text-ink-secondary bg-cream-surface border border-warm-border hover:bg-cream-muted hover:text-ink-primary transition-all cursor-pointer"
                    >
                      <Eye className="w-3.5 h-3.5 text-gold-dark" />
                      <span>Inspect Schema</span>
                    </button>
                    <a
                      href={getExportCsvUrl(ds.id)}
                      target="_blank"
                      rel="noreferrer"
                      className="inline-flex items-center justify-center p-2 rounded-full text-ink-secondary bg-cream-surface border border-warm-border hover:bg-cream-muted hover:text-ink-primary transition-all"
                      title="Export Enriched Delivery CSV"
                    >
                      <Download className="w-3.5 h-3.5" />
                    </a>
                  </div>

                  <button
                    onClick={() => router.push(`/evaluation?dataset_id=${ds.id}`)}
                    className="w-full inline-flex items-center justify-center gap-1.5 px-4 py-2 rounded-full text-xs font-bold text-white bg-ink-primary hover:bg-black shadow-sm transition-all cursor-pointer hover:scale-[1.02]"
                  >
                    <span>Run Dynamic Evaluation</span>
                    <ArrowRight className="w-3.5 h-3.5" />
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Master Reference Data Section */}
      <div className="space-y-6">
        <div>
          <span className="text-[10px] font-bold font-mono tracking-widest uppercase text-gold-dark block">
            SHARED KNOWLEDGE REGISTRY
          </span>
          <h2 className="text-xl font-extrabold text-ink-primary tracking-tight">
            Master Reference Data Registries ({references.length})
          </h2>
          <p className="text-xs text-ink-muted mt-0.5">
            Reusable master tables loaded and cached once in-memory for zero-latency deterministic enrichment.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {references.map((ref) => (
            <div
              key={ref.id}
              className="p-5 rounded-2xl bg-white border border-warm-border hover:border-gold-border hover:shadow-subtle transition-all flex flex-col justify-between gap-3"
            >
              <div className="flex items-center justify-between">
                <span className="text-[10px] font-bold font-mono uppercase px-2 py-0.5 rounded bg-cream-muted text-ink-secondary border border-warm-subtle">
                  {ref.type}
                </span>
                <span className="text-[10px] font-bold font-mono uppercase px-2 py-0.5 rounded-full bg-accent-emeraldBg text-accent-emerald border border-accent-emeraldBorder flex items-center gap-1">
                  <CheckCircle2 className="w-3 h-3" />
                  <span>{ref.status}</span>
                </span>
              </div>

              <div>
                <h4 className="text-xs font-bold text-ink-primary">{ref.name}</h4>
                <p className="text-[11px] text-ink-secondary mt-1 leading-relaxed">{ref.description}</p>
              </div>

              <div className="text-[10px] font-mono text-ink-muted flex items-center justify-between pt-2 border-t border-warm-subtle">
                <span>File: {ref.filename}</span>
                <span className="font-bold text-gold-dark">{ref.records_count} records</span>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Schema Mapping & Preview Modal */}
      {previewData && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/40 backdrop-blur-sm animate-in fade-in duration-200">
          <div className="w-full max-w-3xl bg-white border border-warm-border rounded-3xl p-7 sm:p-9 shadow-elevated space-y-6 max-h-[90vh] overflow-y-auto">
            <div className="flex items-center justify-between pb-4 border-b border-warm-subtle">
              <div className="flex items-center gap-3">
                <div className="p-2.5 rounded-2xl bg-gold-soft text-gold-dark border border-gold-border">
                  <Sliders className="w-5 h-5" />
                </div>
                <div>
                  <span className="text-[10px] font-bold font-mono tracking-widest uppercase text-gold-dark block">
                    SCHEMA INFERENCE &amp; COLUMN MAPPING
                  </span>
                  <h3 className="text-base font-extrabold text-ink-primary">
                    {previewData.metadata.name}
                  </h3>
                </div>
              </div>
              <button
                onClick={() => setPreviewData(null)}
                className="text-xs font-semibold text-ink-muted hover:text-ink-primary px-3 py-1.5 rounded-full bg-cream-surface border border-warm-border cursor-pointer"
              >
                Close
              </button>
            </div>

            {/* Column Mapping Form */}
            <div className="space-y-4">
              <h4 className="text-xs font-bold uppercase tracking-wider text-ink-primary">
                RefineIQ Universal Column Mapping
              </h4>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                {(["mpn", "description", "manufacturer", "brand"] as const).map((field) => (
                  <div key={field} className="space-y-1.5">
                    <label className="text-xs font-bold uppercase tracking-wider text-ink-secondary">
                      {field === "mpn"
                        ? "MPN (Part Number)"
                        : field === "description"
                        ? "Product Description"
                        : field === "manufacturer"
                        ? "Manufacturer Name"
                        : "Brand Candidate"}
                    </label>
                    <select
                      value={editingMapping[field] || ""}
                      onChange={(e) =>
                        setEditingMapping((prev) => ({
                          ...prev,
                          [field]: e.target.value || null,
                        }))
                      }
                      className="w-full bg-cream-surface border border-warm-border rounded-2xl px-4 py-2 text-xs font-mono text-ink-primary focus:outline-none focus:ring-1 focus:ring-gold-dark shadow-xs cursor-pointer"
                    >
                      <option value="">-- Unmapped / None --</option>
                      {previewData.columns.map((col) => (
                        <option key={col} value={col}>
                          {col}
                        </option>
                      ))}
                    </select>
                  </div>
                ))}
              </div>
            </div>

            {/* 5-Row Data Preview Table */}
            <div className="space-y-2">
              <h4 className="text-xs font-bold uppercase tracking-wider text-ink-primary">
                Raw Sample Preview (First 5 Rows)
              </h4>
              <div className="overflow-x-auto max-h-56 border border-warm-border rounded-2xl">
                <table className="w-full text-left text-xs border-collapse font-mono">
                  <thead className="bg-cream-surface sticky top-0 text-[10px] font-bold uppercase text-ink-muted border-b border-warm-border">
                    <tr>
                      {previewData.columns.map((col) => (
                        <th key={col} className="p-2.5 whitespace-nowrap border-r border-warm-subtle last:border-r-0">
                          {col}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-warm-subtle text-[11px]">
                    {previewData.preview_rows.map((row, rIdx) => (
                      <tr key={rIdx} className="hover:bg-cream-surface/50">
                        {previewData.columns.map((col) => (
                          <td key={col} className="p-2.5 whitespace-nowrap max-w-xs truncate border-r border-warm-subtle last:border-r-0 text-ink-secondary">
                            {String(row[col] ?? "")}
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

            {/* Modal Actions */}
            <div className="flex items-center justify-end gap-3 pt-4 border-t border-warm-subtle">
              <button
                onClick={() => setPreviewData(null)}
                className="px-5 py-2 rounded-full text-xs font-semibold text-ink-secondary bg-cream-surface border border-warm-border hover:bg-cream-muted cursor-pointer"
              >
                Cancel
              </button>
              <button
                onClick={handleSaveMapping}
                disabled={isSavingMapping}
                className="px-6 py-2 rounded-full text-xs font-bold text-white bg-ink-primary hover:bg-black shadow-sm transition-all cursor-pointer"
              >
                <span>{isSavingMapping ? "Saving..." : "Confirm & Save Mapping"}</span>
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
