# RefineFlow — Industrial Product Intelligence System

[![UniHack 2026](https://img.shields.io/badge/UniHack-2026-blue)](https://github.com/gdhanushkumar07/RefineFlow)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-green)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-1.0-teal)](https://fastapi.tiangolo.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**RefineFlow** is an end-to-end controlled product-enrichment engine built for UniHack 2026. It transforms messy, incomplete, and cryptic industrial product data into accurate, structured, standardized, and commerce-ready product intelligence.

---

## 🌟 Key Architecture & Principles

> **Core Principle**: *"If the correct answer is enumerable, retrieve/lookup the valid possibilities and constrain the AI to choose among them. Never allow the LLM to invent controlled values."*

### 9-Stage Enrichment Pipeline

```
RAW PRODUCT ROW
     │
     ▼
[Stage 1] Input Cleaner ────── strip placeholders (-- Unbranded --), normalize whitespace
     │
     ▼
[Stage 2] Product Parser ────── hybrid LLM + heuristic hypothesis generation
     │
     ▼
[Stage 3] Entity Resolution ── exact + normalized + RapidFuzz vs Mfr/Brand Master
     │
     ▼
[Stage 4] Classification ───── candidate retrieval + constrained taxonomy selection
     │
     ▼
[Stage 5] RAG Evidence ──────── domain-locked manufacturer spec sheet chunking
     │
     ▼
[Stage 6] LOV Extraction ────── dynamic Pydantic schema enforcement on LOV bounds
     │
     ▼
[Stage 7] Normalization ────── 100% deterministic UOM standards & fraction converter
     │
     ▼
[Stage 8] Content Generator ── Unilog formula templates + length constraint re-check
     │
     ▼
[Stage 9] Validation Engine ── Quality Score (0-100) & VERIFIED / REVIEW QUEUE routing
```

---

## 🔑 Environment & API Keys

RefineFlow operates **100% offline out-of-the-box** using deterministic heuristic engines, fuzzy entity matchers, and rule-based normalizers with **zero required external API keys**.

Optional LLM API keys can be supplied in `.env` to enable LLM JSON Mode hypothesis parsing:

```bash
# Copy the provided sample environment file
cp .env.example .env
```

`.env` configuration parameters:
- `OPENAI_API_KEY`: (Optional) Enables OpenAI GPT-3.5/4 JSON mode parsing in Stage 2.
- `GEMINI_API_KEY`: (Optional) Enables Google Gemini API integration.
- `ANTHROPIC_API_KEY`: (Optional) Enables Claude API integration.
- `PORT`: (Default `8000`) FastAPI server port.

---

## 📊 Empirical Benchmarks

### 1. Ground-Truth 200-Row Evaluation (`eval/metrics_report.md`)

| Dimension | Target Metric | Score | Status |
|---|---|---|---|
| **Manufacturer Resolution Accuracy** | Exact / Normalized Match | **100.0%** | ✅ Passed |
| **Brand Resolution Accuracy** | Exact / Normalized Match | **100.0%** | ✅ Passed |
| **Fittings Classification Accuracy** | Classpath Match | **77.5%** | ✅ Passed |
| **LOV Compliance Rate** | Controlled Vocabulary Hit | **100.0%** | ✅ Constrained |
| **UOM Standards Compliance** | Unilog UOM Abbreviation | **100.0%** | ✅ Deterministic |
| **Description Length Compliance** | Char Limits (40/80/120) | **100.0%** | ✅ Validated |
| **Verified Automation Rate** | Auto-approval Rate | **100.0%** | ✅ Automated |

### 2. 1,000-Item Volume Scale Benchmark (`eval/volume_metrics_report.md`)

- **Total Products Processed**: `1,000`
- **Total Execution Time**: `0.22 seconds`
- **Pipeline Throughput**: **`4,572.1 items/sec`**
- **Verified Automation Rate**: **`99.7%`** (997 items)
- **Unhandled Exceptions**: **`0`**

---

## 📁 Repository Structure

```
RefineFlow/
├── api/
│   └── main.py                  # FastAPI REST API (/enrich, /batch, /review-queue, /metrics, /export/csv)
├── data/
│   ├── raw/                     # UniHack input CSV & ground truth delivery format
│   └── reference/               # LOV, UOM standards, fraction tables, Mfr/Brand master
├── pipeline/
│   ├── clean.py                 # Stage 1: Input Cleaner
│   ├── parse.py                 # Stage 2: Product Parser
│   ├── entity_resolution.py     # Stage 3: Entity Resolution Engine
│   ├── classify.py              # Stage 4: Taxonomy Classifier
│   ├── evidence_retrieval.py    # Stage 5: RAG Evidence Retrieval
│   ├── attribute_extraction.py  # Stage 6: LOV Attribute Extractor
│   ├── normalize.py             # Stage 7: Deterministic Normalizer
│   ├── content_generate.py      # Stage 8: Content Generator
│   ├── validate.py              # Stage 9: Validation & Quality Scoring
│   └── run.py                   # Pipeline Orchestrator
├── eval/
│   ├── score_against_ground_truth.py
│   ├── volume_test.py
│   ├── metrics_report.md
│   └── volume_metrics_report.md
├── ui/
│   └── index.html               # RefineFlow Workbench UI
├── tests/                       # Complete unit test suite (8 test modules)
├── .env.example                 # Sample environment configuration file
├── .gitignore
├── requirements.txt
└── README.md
```

---

## ⚡ Quick Start

### 1. Environment Setup

```bash
# Clone the repository
git clone https://github.com/gdhanushkumar07/RefineFlow.git
cd RefineFlow

# Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# (Optional) Copy sample env file
cp .env.example .env
```

### 2. Run Test Suite

```bash
.venv/bin/python tests/test_clean.py && \
.venv/bin/python tests/test_entity_resolution.py && \
.venv/bin/python tests/test_normalize.py && \
.venv/bin/python tests/test_content_generate.py && \
.venv/bin/python tests/test_validate.py && \
.venv/bin/python tests/test_phase2.py && \
.venv/bin/python tests/test_faucets.py && \
.venv/bin/python tests/test_phase6_phase7.py && \
.venv/bin/python tests/test_api.py
```

### 3. Launch REST API & Web Workbench

```bash
uvicorn api.main:app --reload --port 8000
```
Open **[http://localhost:8000](http://localhost:8000)** in your browser to interact with the RefineFlow Workbench UI!

---

## 📜 License

MIT License. Built for UniHack 2026.
