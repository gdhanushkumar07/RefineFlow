# Product Intelligence Copilot — Implementation Plan

**One-liner:** We transform incomplete industrial product data into evidence-backed, standardized product intelligence using constrained AI, manufacturer-source RAG, entity resolution, and automated quality validation — not an "LLM wrapper."

---

## 1. Scope decision

| Decision | Choice | Why |
|---|---|---|
| Primary demo category | **Fittings** | Best-specified many-to-one normalization problem (1,472 variants → 515 canonical connection types; 464 → 113 materials); makes entity resolution *visibly* impressive |
| Stretch category | **Faucets** | Fully specified end-to-end (classpath, UNSPSC, attribute order, style guide) — good second data point to prove generality |
| Ground truth for scoring | 200-item Input vs Delivery Format file | Only place we can measure right vs wrong |
| Volume test | 1,000-item file | Run pipeline at scale *after* the narrow slice works, report throughput/coverage, not per-field accuracy (no ground truth there) |
| What we will NOT attempt | All 252 columns for every row | Explicitly rejected — depth beats breadth per the brief |

**Pipeline steps we own end-to-end:** input cleaning → entity resolution → classification → manufacturer-source evidence retrieval → LOV-constrained attribute extraction → deterministic normalization → templated content generation → validation/confidence scoring → human-review queue.

---

## 2. Architecture

```
RAW ROW
  │
  ▼
[1] Input Cleaner ── strip placeholders, normalize whitespace/case
  │
  ▼
[2] Product Parser (LLM, unconstrained-lite) ── rough MPN/brand/type/dims from Part_Desc
  │
  ├──────────────┬───────────────┐
  ▼              ▼               │
[3] Entity      [4] Classification│
Resolution      (retrieve→select) │
(fuzzy+exact     against LOV      │
 vs 27k master)  classpaths       │
  │              │                │
  └──────┬───────┘                │
         ▼                        │
[5] Evidence Retrieval (RAG) ◄────┘
   manufacturer domain only → PDF/HTML → chunk → embed → retrieve
         │
         ▼
[6] Attribute Extraction (LOV-constrained LLM, JSON schema)
         │
         ▼
[7] Deterministic Normalization (UOM table + fraction/decimal lookup — NO LLM)
         │
         ▼
[8] Content Generator (templated slots + LLM only for free-text fields)
         │
         ▼
[9] Validation Engine (LOV check, char limits, UOM check, evidence check)
         │
    ┌────┴────┐
    ▼         ▼
VERIFIED   REVIEW QUEUE
```

Guiding rule for every stage: **if the correct answer is enumerable, look it up; only ask the LLM to choose among retrieved candidates or fill a template — never to invent.**

---

## 3. Repo / folder structure

```
product-intelligence-copilot/
├── data/
│   ├── raw/                     # provided files, untouched
│   ├── reference/                # LOV, UOM, fraction, manufacturer/brand — loaded once, cached as parquet
│   └── processed/
├── pipeline/
│   ├── clean.py                  # stage 1
│   ├── parse.py                  # stage 2
│   ├── entity_resolution.py      # stage 3
│   ├── classify.py               # stage 4
│   ├── evidence_retrieval.py     # stage 5 (scrape + chunk + embed)
│   ├── attribute_extraction.py   # stage 6
│   ├── normalize.py              # stage 7
│   ├── content_generate.py       # stage 8
│   ├── validate.py               # stage 9 + quality score
│   └── run.py                    # orchestrator, one row in → record out
├── prompts/
│   ├── parse_row.txt
│   ├── classify_select.txt
│   ├── extract_attributes.txt
│   └── generate_description.txt
├── eval/
│   ├── score_against_ground_truth.py
│   └── metrics_report.md         # auto-generated
├── api/
│   └── main.py                   # FastAPI: /enrich, /batch, /review-queue
├── ui/                            # Next.js workbench
└── README.md
```

---

## 4. Module specs

### Stage 1 — Input Cleaner
- Input: raw row (dict).
- Logic: regex/dict-based placeholder removal (`-- Unbranded --`, `-- No Unilog Brand --`, `-- No DIB Brand --` → `None`); collapse whitespace; keep original string alongside cleaned string for traceability.
- Output: `CleanedRow`.
- No LLM.

### Stage 2 — Product Parser
- Input: `Part_Desc`, `Mfg_Part_Num`.
- Logic: single LLM call, low temperature, JSON output — rough guess at brand token, product-type token, dimension tokens, pack-count. This is *hypothesis generation*, not final truth — everything here gets re-verified downstream.
- Output: `ParsedHints { brand_guess, type_guess, dims_raw[], mpn }`.

### Stage 3 — Entity Resolution
- Input: `Part_Manuf`, `E1_Brand`, `ParsedHints.brand_guess`.
- Logic pipeline: **exact match → normalized match (casefold, strip Inc/LLC/®) → fuzzy match (RapidFuzz token_sort_ratio, threshold ≥ 90) → embedding similarity fallback → LLM disambiguation only if top-2 candidates are within 5 points of each other.**
- Output: `{ manufacturer_name, manufacturer_code, brand_name, brand_code, match_method, match_score }`.
- This is the cheapest, highest-confidence win in the whole system — lead the demo with it.

### Stage 4 — Classification
- Input: cleaned description + parsed type guess.
- Logic: embed the description, retrieve top-5 candidate classpaths from `Unicat_Lov` (or the category-specific LOV if scope-locked to Fittings/Faucets) via FAISS/pgvector cosine similarity, then LLM **selects one from the 5** (never free-generates a path) and returns a confidence.
- Validation: reject any classpath the LLM outputs that isn't in the retrieved candidate list — hard constraint, not a suggestion.
- Output: `{ classpath, dept, class, fine, confidence }`.

### Stage 5 — Evidence Retrieval (manufacturer-source RAG)
- Input: resolved manufacturer + MPN.
- Logic: search manufacturer's own domain only (`site:manufacturer.com {MPN}` or a small curated domain map) → fetch product/spec page or PDF → chunk (structure-aware: headers/tables as atomic units) → embed → store in FAISS/Chroma.
- Sourcing rule enforced in code: reject any URL not on the resolved manufacturer's domain (marketplaces/distributors explicitly excluded per guidelines).
- Output: `EvidenceChunks[]` each tagged with `source_url`.
- If nothing found within domain: mark `evidence_status = "none"` and proceed — don't block the pipeline, just lower confidence later.

### Stage 6 — Attribute Extraction
- Input: `classpath` → look up its allowed attribute list + permitted/normalized values from the category LOV.
- Logic: one LLM call per item with **JSON schema function-calling**, schema keys = the LOV's attribute labels for that classpath, enum constraints = LOV normalized values where the LOV defines a closed set. Provide `EvidenceChunks` as context so the model extracts from evidence rather than the description alone when evidence exists.
- Output: `{ attribute_label: {value, uom, source: "evidence"|"description"|"unmatched"} }`.

### Stage 7 — Normalization
- Input: raw attribute values/UOMs.
- Logic: deterministic lookups only:
  - UOM string → approved abbreviation (`Unilog_Master_UOM_Standards`).
  - Decimal ↔ fraction conversion (`Decimal_Fraction.xlsx`, read as 4 stacked column-pairs).
  - Spacing rule: always `<number> <space> <uom>`.
- No LLM in this stage — full determinism is the point.

### Stage 8 — Content Generator
- Input: fully normalized, validated attribute set.
- Logic: content-guideline formulas encoded as literal Python templates (e.g. `Title = f"{brand} {series} {mpn} {item_type} With {feature1}, {feature2}, {material}"`). LLM is invoked **only** for the genuinely free-text fields (marketing description), few-shot prompted with the 2–3 most similar completed rows from the 200-item ground truth, and immediately re-checked programmatically against char-limit/casing rules — regenerate once if it fails, else send to review queue.
- Output: `{ invoice_desc, mobile_desc, short_desc, long_desc, marketing_desc }`.

### Stage 9 — Validation & Quality Score
- Checks per record: manufacturer/brand in master list (Y/N), every attribute value in LOV (Y/N), every UOM approved (Y/N), every description within its char limit (Y/N), evidence present for ≥1 extracted attribute (Y/N).
- **Quality score** (0–100):

```
score = 0.30 * evidence_coverage
      + 0.30 * lov_validity_rate
      + 0.20 * format_compliance_rate
      + 0.20 * field_completeness_rate
```

- `score ≥ 85` → `VERIFIED`; else → `HUMAN REVIEW REQUIRED` with a reasons list (e.g. "⚠ Manufacturer ambiguous", "⚠ 3 attributes lack evidence").

---

## 5. Tech stack

| Layer | Choice |
|---|---|
| Backend | Python + FastAPI |
| LLM | Claude/GPT with structured/JSON-schema output (tool-calling), low temperature |
| Retrieval | FAISS or pgvector; sentence-transformers embeddings |
| Fuzzy matching | RapidFuzz |
| Data | Pandas for prototyping → PostgreSQL for the running system |
| Doc processing | PDF text/table extraction (pdfplumber or similar) + HTML→markdown for manufacturer pages |
| Frontend | Next.js/React — "enrichment workbench" (raw input | AI understanding | evidence | generated content | validation) |
| Eval | Custom Python script, outputs a metrics_report.md per run |

Explicitly **not** building a knowledge graph as the centerpiece — RAG + entity resolution + constrained generation + validation is the higher-leverage, more demoable combination for hackathon time constraints. Graph structure is a stretch goal only.

---

## 6. Build timeline (assume ~30 working hours across a team of 3–4)

| Hours | Milestone | Owner focus |
|---|---|---|
| 0–2 | Load & inspect all reference files; build cleaned lookup tables (manufacturer/brand parquet, UOM dict, fraction dict, category LOV subset for Fittings) | Data lead |
| 2–6 | Stage 1–3 (clean, parse, entity resolution) working on the 200-item file; spot-check against ground truth | Backend #1 |
| 2–6 | Stage 4 (classification: embed + retrieve + constrained select) | Backend #2 |
| 6–12 | Stage 5 (evidence retrieval: domain-locked search + fetch + chunk + embed) on ~20 Fittings items first | Backend #2 |
| 6–12 | Stage 6–7 (LOV-constrained attribute extraction + deterministic normalization) | Backend #1 |
| 12–18 | Stage 8 (templated content generation, few-shot from ground truth, char-limit re-check) | Backend #1 |
| 12–18 | Stage 9 (validation engine + quality score) + review-queue data model | Backend #2 |
| 14–22 | UI: workbench view (raw → AI understanding → evidence → content → validation/score) | Frontend |
| 18–24 | Eval script: run full pipeline on all 200 ground-truth rows, produce field-accuracy / LOV-hit-rate / char-limit-compliance report | Data lead |
| 22–26 | Run at volume on a slice of the 1,000-item file (coverage/throughput numbers only) | Backend #2 |
| 26–30 | Polish demo flow, fix worst failure modes surfaced by eval, write pitch script | Everyone |

**Checkpoint discipline:** at hour 12, hour 18, and hour 24, re-run the eval script — if accuracy is trending down or stalled, cut scope (e.g., drop Faucets stretch, or drop the marketing-description field) rather than pushing forward blind.

---

## 7. Evaluation plan

Run against the 200-item ground truth and report, per field group:

- **Entity resolution accuracy** — % rows where predicted manufacturer/brand exactly matches ground truth.
- **Classification accuracy** — % rows where predicted classpath matches ground truth exactly / partially (dept correct, class correct, fine correct — report each level).
- **Attribute field accuracy** — % of LOV-applicable attributes correctly extracted (value match, not just presence).
- **LOV hit rate** — % of generated attribute values that exist in the controlled vocabulary (should be ~100% by construction if Stage 6 is implemented correctly — report exceptions as pipeline bugs).
- **Character-limit / casing compliance** — % of generated descriptions passing the format rule for each field type.
- **Evidence coverage** — % of extracted attributes with a manufacturer-source citation vs description-only.

Output a single `metrics_report.md` the demo can screenshot directly — judges explicitly said they'll look for this.

---

## 8. Demo flow (workbench UI)

1. **Left panel** — raw input row as delivered (MPN + cryptic description).
2. **Center panel** — "AI Product Understanding": manufacturer, brand, product type, key attributes, each with a ✓ and the resolution method (exact/fuzzy/LLM-disambiguated).
3. **Right panel** — "Evidence": manufacturer source URL, whether a spec sheet was retrieved, per-attribute source tag.
4. **Below** — generated content (title, mobile desc, invoice desc, long desc) with live char-count against the limit.
5. **Bottom** — Validation checklist + Quality Score (e.g. `96/100 — VERIFIED`) or `HUMAN REVIEW REQUIRED` with reasons.
6. Batch view — run the full 200 rows, show the live metrics dashboard.

**Pitch line:** "This isn't 'AI generates product descriptions.' It's constrained AI + manufacturer-source RAG + entity resolution + automated quality validation, turning incomplete industrial data into evidence-backed product intelligence — and we can show you exactly why we trust every field."

---

## 9. Risks & fallbacks

| Risk | Mitigation |
|---|---|
| Manufacturer sites block scraping / rate-limit | Pre-cache a static set of spec PDFs for the demo items; fall back gracefully to `evidence_status = "none"` rather than crashing |
| LLM ignores JSON schema / hallucinates a non-LOV value | Hard post-validation reject + retry once + route to review queue on second failure — never let an invalid value reach output |
| Classification embedding retrieval misses the right classpath | Pre-filter to the single locked category (Fittings) for the guaranteed-good demo path; treat full-taxonomy classification as a stretch metric only |
| Time runs out before Stage 8/9 | Stages 1–4 (clean → resolve → classify) plus the eval script alone is still a coherent, demoable, *correct* partial system — cut content generation before cutting validation |
| Ground-truth mismatches in the delivery file itself (blank UNSPSC, mismatched brand/manufacturer noted in the brief) | Don't silently "fix" these in scoring — report them as known ground-truth noise so the eval numbers stay honest |

---

## 10. Stretch goals (only after core is verified working)

- Add Faucets as a second fully-scored category to show generalization.
- Knowledge-graph layer over resolved manufacturers/brands/classpaths for downstream querying (explicitly deferred — not core).
- Active-learning loop: human review-queue corrections feed back into few-shot examples for Stage 8.
