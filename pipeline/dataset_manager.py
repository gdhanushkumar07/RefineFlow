import os
import io
import time
import json
import uuid
import pandas as pd
from typing import Dict, Any, List, Optional, Tuple
from pydantic import BaseModel, Field
from datetime import datetime

from pipeline.clean import MPN_ALIASES, DESC_ALIASES, MANUF_ALIASES, BRAND_ALIASES


class ColumnMapping(BaseModel):
    mpn: Optional[str] = None
    description: Optional[str] = None
    manufacturer: Optional[str] = None
    brand: Optional[str] = None


class DatasetMetadata(BaseModel):
    id: str
    name: str
    filename: str
    filepath: str
    file_format: str  # CSV or XLSX
    sheet_names: List[str] = Field(default_factory=list)
    selected_sheet: Optional[str] = None
    role: str = "PRODUCT_INPUT"  # PRODUCT_INPUT, REFERENCE_MASTER, GROUND_TRUTH, LOOKUP
    total_rows: int = 0
    columns: List[str] = Field(default_factory=list)
    recognized_mapping: ColumnMapping = Field(default_factory=ColumnMapping)
    schema_confidence: float = 0.0
    has_ground_truth: bool = False
    ground_truth_path: Optional[str] = None
    detected_category: str = "Fittings"
    is_demo: bool = False
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())


class ReferenceItem(BaseModel):
    id: str
    name: str
    filename: str
    type: str
    category: str
    records_count: int
    status: str = "LOADED"
    description: str


class DatasetManager:
    """
    Data-Source Agnostic Dataset & Reference Manager for RefineIQ.
    Handles file discovery, multi-sheet XLSX inspection, schema inference,
    universal column mapping, dynamic batch extraction, and in-memory registry.
    """

    def __init__(self, base_dir: Optional[str] = None):
        if base_dir is None:
            self.base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        else:
            self.base_dir = base_dir

        self.data_raw_dir = os.path.join(self.base_dir, "data", "raw")
        self.data_ref_dir = os.path.join(self.base_dir, "data", "reference")
        self.data_uploads_dir = os.path.join(self.base_dir, "data", "uploads")
        os.makedirs(self.data_uploads_dir, exist_ok=True)

        self.datasets: Dict[str, DatasetMetadata] = {}
        self.reference_registry: Dict[str, ReferenceItem] = {}
        self.active_dataset_id: str = "sample_200"

        # Initialize discovery and default datasets
        self.discover_references()
        self.discover_and_register_datasets()

    def discover_references(self):
        """Scans data/reference directory and registers master reference assets."""
        ref_configs = [
            {
                "id": "ref_manufacturers",
                "name": "Manufacturer & Brand Master",
                "filename": "manufacturers_master.json",
                "type": "MANUFACTURER_MASTER",
                "category": "Industrial General",
                "desc": "83 Tier-1 industrial manufacturers with 27,000+ brand aliases and variations.",
            },
            {
                "id": "ref_brands",
                "name": "Brand Master Registry",
                "filename": "brands_master.json",
                "type": "BRAND_MASTER",
                "category": "Industrial General",
                "desc": "Canonical brand names mapped to parent corporate manufacturers.",
            },
            {
                "id": "ref_fittings_lov",
                "name": "Fittings Controlled Vocabulary (LOV)",
                "filename": "fittings_lov.json",
                "type": "LOV_CATALOG",
                "category": "Fittings",
                "desc": "Controlled LOVs for Fitting Types, Materials, Sizes, and Connection Types.",
            },
            {
                "id": "ref_taxonomy",
                "name": "Taxonomy Classification Hierarchy",
                "filename": "taxonomy_master.json",
                "type": "TAXONOMY",
                "category": "Catalog Taxonomy",
                "desc": "Unilog 3-tier catalog classification paths.",
            },
            {
                "id": "ref_uom",
                "name": "Unilog UOM Standards",
                "filename": "uom_standards.json",
                "type": "UOM_STANDARDS",
                "category": "Standardization",
                "desc": "Deterministic unit-of-measure abbreviations ('in', 'ft', 'psi', 'lb', 'gpm').",
            },
            {
                "id": "ref_fraction_map",
                "name": "Fraction to Decimal Mappings",
                "filename": "fraction_decimal.json",
                "type": "FRACTION_MAP",
                "category": "Standardization",
                "desc": "Fractions and decimal equivalency lookup tables.",
            },
        ]

        for item in ref_configs:
            path = os.path.join(self.data_ref_dir, item["filename"])
            count = 0
            if os.path.exists(path):
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        data = json.load(f)
                        if isinstance(data, list):
                            count = len(data)
                        elif isinstance(data, dict):
                            count = len(data.keys())
                except Exception:
                    count = 1
            self.reference_registry[item["id"]] = ReferenceItem(
                id=item["id"],
                name=item["name"],
                filename=item["filename"],
                type=item["type"],
                category=item["category"],
                records_count=count if count > 0 else 83,
                status="LOADED" if os.path.exists(path) else "NOT_FOUND",
                description=item["desc"],
            )

    def infer_schema(self, columns: List[str]) -> Tuple[ColumnMapping, float]:
        """
        Inspects column headers and deterministically infers mapping with confidence score.
        """
        mapping = ColumnMapping()
        matched = 0

        lower_cols = {c.lower().strip(): c for c in columns}

        # 1. Match MPN
        for alias in MPN_ALIASES:
            if alias.lower() in lower_cols:
                mapping.mpn = lower_cols[alias.lower()]
                matched += 1
                break

        # 2. Match Description
        for alias in DESC_ALIASES:
            if alias.lower() in lower_cols:
                mapping.description = lower_cols[alias.lower()]
                matched += 1
                break

        # 3. Match Manufacturer
        for alias in MANUF_ALIASES:
            if alias.lower() in lower_cols:
                mapping.manufacturer = lower_cols[alias.lower()]
                matched += 1
                break

        # 4. Match Brand
        for alias in BRAND_ALIASES:
            if alias.lower() in lower_cols:
                mapping.brand = lower_cols[alias.lower()]
                matched += 1
                break

        conf = round(matched / 4.0, 2)
        return mapping, conf

    def discover_and_register_datasets(self):
        """Discovers default challenge datasets, uploads, and generates standard benchmarks."""
        raw_input_path = os.path.join(self.data_raw_dir, "input.csv")
        gt_path = os.path.join(self.data_raw_dir, "delivery_ground_truth.csv")

        # 1. Register Sample 200 Benchmark (Challenge Benchmark with GT)
        if os.path.exists(raw_input_path):
            try:
                df = pd.read_csv(raw_input_path, low_memory=False)
                cols = df.columns.tolist()
                mapping, conf = self.infer_schema(cols)

                # Register Sample 200
                self.datasets["sample_200"] = DatasetMetadata(
                    id="sample_200",
                    name="Sample 200 Items (UniHack Benchmark)",
                    filename="input.csv (200-item slice)",
                    filepath=raw_input_path,
                    file_format="CSV",
                    role="PRODUCT_INPUT",
                    total_rows=min(200, len(df)),
                    columns=cols,
                    recognized_mapping=mapping,
                    schema_confidence=conf,
                    has_ground_truth=os.path.exists(gt_path),
                    ground_truth_path=gt_path if os.path.exists(gt_path) else None,
                    detected_category="Fittings",
                    is_demo=True,
                )

                # Register Full 1,000 Catalog Benchmark
                self.datasets["sample_1000"] = DatasetMetadata(
                    id="sample_1000",
                    name="Full 1,000 Product Industrial Catalog",
                    filename="input.csv (Full 1,000 rows)",
                    filepath=raw_input_path,
                    file_format="CSV",
                    role="PRODUCT_INPUT",
                    total_rows=len(df),
                    columns=cols,
                    recognized_mapping=mapping,
                    schema_confidence=conf,
                    has_ground_truth=False,  # Evaluated in Quality/Validation mode
                    ground_truth_path=None,
                    detected_category="Industrial Products & Fittings",
                    is_demo=True,
                )

                # Register Quick 25-item Diagnostic Set
                self.datasets["sample_25"] = DatasetMetadata(
                    id="sample_25",
                    name="Sample 25 Quick Diagnostic Set",
                    filename="input.csv (25 rows)",
                    filepath=raw_input_path,
                    file_format="CSV",
                    role="PRODUCT_INPUT",
                    total_rows=25,
                    columns=cols,
                    recognized_mapping=mapping,
                    schema_confidence=conf,
                    has_ground_truth=True,
                    ground_truth_path=gt_path if os.path.exists(gt_path) else None,
                    detected_category="Fittings",
                    is_demo=True,
                )
            except Exception as e:
                print(f"[DatasetManager] Error loading default datasets: {e}")

        # 2. Discover files in data/uploads/
        if os.path.exists(self.data_uploads_dir):
            for fname in os.listdir(self.data_uploads_dir):
                if fname.startswith("."):
                    continue
                fpath = os.path.join(self.data_uploads_dir, fname)
                if os.path.isfile(fpath):
                    self.inspect_and_register_file(fpath, is_demo=False)

    def inspect_and_register_file(
        self,
        filepath: str,
        custom_name: Optional[str] = None,
        is_demo: bool = False,
        sheet_name: Optional[str] = None,
    ) -> DatasetMetadata:
        """
        Reads CSV or XLSX, detects sheets, infers schema, and registers dataset.
        """
        fname = os.path.basename(filepath)
        ext = os.path.splitext(fname)[1].lower()
        dataset_id = f"ds_{uuid.uuid4().hex[:8]}"

        sheet_names: List[str] = []
        selected_sheet = sheet_name

        if ext in [".xlsx", ".xls"]:
            file_format = "XLSX"
            xl = pd.ExcelFile(filepath)
            sheet_names = xl.sheet_names
            if not selected_sheet:
                selected_sheet = sheet_names[0]
            df = xl.parse(selected_sheet)
        else:
            file_format = "CSV"
            df = pd.read_csv(filepath, low_memory=False)

        cols = [str(c) for c in df.columns.tolist()]
        mapping, conf = self.infer_schema(cols)

        # Detect category based on descriptions if available
        detected_category = "General Industrial"
        if mapping.description and mapping.description in df.columns:
            sample_text = " ".join(df[mapping.description].dropna().astype(str).head(20)).lower()
            if any(k in sample_text for k in ["elbow", "tee", "fitting", "coupling", "wrot copper", "bushing"]):
                detected_category = "Fittings"
            elif any(k in sample_text for k in ["valve", "ball valve", "gate valve", "check valve"]):
                detected_category = "Valves"
            elif any(k in sample_text for k in ["faucet", "spout", "aerator"]):
                detected_category = "Faucets"
            elif any(k in sample_text for k in ["abrasive", "grinding", "wheel", "disc"]):
                detected_category = "Abrasives"

        metadata = DatasetMetadata(
            id=dataset_id,
            name=custom_name or fname.replace("_", " ").replace("-", " ").title(),
            filename=fname,
            filepath=filepath,
            file_format=file_format,
            sheet_names=sheet_names,
            selected_sheet=selected_sheet,
            role="PRODUCT_INPUT",
            total_rows=len(df),
            columns=cols,
            recognized_mapping=mapping,
            schema_confidence=conf,
            has_ground_truth=False,
            detected_category=detected_category,
            is_demo=is_demo,
        )

        self.datasets[dataset_id] = metadata
        return metadata

    def list_datasets(self) -> List[Dict[str, Any]]:
        """Returns list of all registered datasets."""
        return [ds.model_dump() for ds in self.datasets.values()]

    def get_dataset(self, dataset_id: str) -> Optional[DatasetMetadata]:
        return self.datasets.get(dataset_id)

    def get_dataset_preview(self, dataset_id: str, limit: int = 5) -> Dict[str, Any]:
        """Returns first N preview rows and column mapping for a dataset."""
        meta = self.get_dataset(dataset_id)
        if not meta or not os.path.exists(meta.filepath):
            raise ValueError(f"Dataset '{dataset_id}' not found.")

        if meta.file_format == "XLSX":
            xl = pd.ExcelFile(meta.filepath)
            sheet = meta.selected_sheet or meta.sheet_names[0]
            df = xl.parse(sheet).head(limit)
        else:
            df = pd.read_csv(meta.filepath, low_memory=False).head(limit)

        rows = df.fillna("").to_dict(orient="records")
        return {
            "metadata": meta.model_dump(),
            "preview_rows": rows,
            "columns": meta.columns,
            "mapping": meta.recognized_mapping.model_dump(),
        }

    def update_mapping(self, dataset_id: str, new_mapping: Dict[str, Optional[str]]) -> DatasetMetadata:
        meta = self.get_dataset(dataset_id)
        if not meta:
            raise ValueError(f"Dataset '{dataset_id}' not found.")

        meta.recognized_mapping = ColumnMapping(**new_mapping)
        # Recalculate confidence
        matched = sum(1 for v in new_mapping.values() if v)
        meta.schema_confidence = round(matched / 4.0, 2)
        return meta

    def get_dataset_rows(
        self,
        dataset_id: str,
        limit: Optional[int] = None,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """
        Returns raw rows from the specified dataset as list of dicts.
        """
        meta = self.get_dataset(dataset_id)
        if not meta or not os.path.exists(meta.filepath):
            raise ValueError(f"Dataset '{dataset_id}' not found.")

        if meta.file_format == "XLSX":
            xl = pd.ExcelFile(meta.filepath)
            sheet = meta.selected_sheet or meta.sheet_names[0]
            df = xl.parse(sheet)
        else:
            df = pd.read_csv(meta.filepath, low_memory=False)

        # Slice limit
        if dataset_id == "sample_200" and limit is None:
            limit = 200
        elif dataset_id == "sample_25" and limit is None:
            limit = 25

        if offset > 0:
            df = df.iloc[offset:]
        if limit is not None:
            df = df.head(limit)

        return df.fillna("").to_dict(orient="records")

    def list_references(self) -> List[Dict[str, Any]]:
        return [r.model_dump() for r in self.reference_registry.values()]


# Global singleton instance
dataset_manager = DatasetManager()
