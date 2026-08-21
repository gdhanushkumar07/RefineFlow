# RefineIQ Frontend (Next.js + React + TypeScript)

This is the production-grade frontend for **RefineIQ**, built with **Next.js (App Router), React, TypeScript, and Tailwind CSS**, featuring an OpenRelay-inspired dark technical aesthetic.

---

## 🚀 Quickstart

### 1. Launch the Backend API (Port 8000)
In the project root:
```bash
source .venv/bin/activate
uvicorn api.main:app --reload --port 8000
```

### 2. Launch the Next.js Frontend (Port 3000)
In the `frontend/` directory:
```bash
cd frontend
npm install
npm run dev -- -p 3000
```

Now open: **[http://localhost:3000](http://localhost:3000)**

---

## 🏛️ Application Architecture

```
frontend/
├── app/
│   ├── layout.tsx             # Root layout with Navbar & Footer
│   ├── page.tsx               # Homepage with Hero, System Flow, How It Works
│   ├── workspace/
│   │   └── page.tsx           # Progressive 6-Stage Enrichment Workspace
│   ├── evaluation/
│   │   └── page.tsx           # 200-Item Ground-Truth Benchmark Console
│   └── review/
│       └── page.tsx           # Human Review & Exception Queue
│
├── components/
│   ├── navigation/
│   │   ├── Navbar.tsx         # Minimalist top nav
│   │   └── Footer.tsx         # Clean footer
│   ├── hero/
│   │   ├── Hero.tsx           # High-impact product headline
│   │   └── SystemPipelineFlow.tsx # 6-stage interactive system visual
│   ├── home/
│   │   └── HowItWorks.tsx     # 6 architecture storytelling cards
│   ├── workspace/
│   │   ├── WorkspaceStepper.tsx # 01 Input -> 06 Ready progress indicator
│   │   ├── PresetSelector.tsx # Curated demo preset chips
│   │   ├── InputStage.tsx     # Clean editor panel
│   │   ├── UnderstandStage.tsx # Product identity & compact attribute list
│   │   ├── RefineStage.tsx    # Before/After diff transformation cards
│   │   └── ReadyStage.tsx     # Commerce-ready showcase card & tabs
│   ├── attributes/
│   │   ├── AttributeInspector.tsx # Compact attribute rows with Why? triggers
│   │   └── WhyModal.tsx       # Explainable audit reasoning modal
│   ├── evidence/
│   │   └── EvidenceStage.tsx  # Manufacturer spec citations
│   ├── validation/
│   │   └── ValidationStage.tsx # 6-factor matrix & Quality Score hero
│   ├── product/
│   │   ├── ProductResultCard.tsx # Screenshot-ready product result card
│   │   └── GeneratedContentTabs.tsx # Title, Short, Mobile, Invoice, Long tabs
│   └── evaluation/
│       ├── BatchStatsHero.tsx # 5 metric cards
│       └── BatchDataTable.tsx # Interactive 200-item table with row navigation
│
├── lib/
│   ├── api.ts                 # Type-safe API client connecting to FastAPI
│   ├── types.ts               # Full TypeScript schemas for backend contracts
│   └── utils.ts               # Tailwind merge & formatting helpers
│
├── tailwind.config.ts         # Curated design tokens
└── tsconfig.json              # Strict TypeScript config
```
