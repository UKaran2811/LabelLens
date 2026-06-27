# 🔍 LabelLens

**Know what you're eating.** Point your camera at a food ingredient label and get an instant, science-backed breakdown of harmful additives, preservatives, and a 0–100 health score — grounded in real EFSA additive data, not guesswork.

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-backend-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=white)
![ChromaDB](https://img.shields.io/badge/ChromaDB-vector%20store-orange)
![Groq](https://img.shields.io/badge/Groq-LLM%20inference-F55036)
![Status](https://img.shields.io/badge/status-early%20development-yellow)

---

## What it does

1. **Snap or upload** a photo of a food label (camera capture, drag-and-drop, or file picker).
2. The image is sent to the backend, where **Groq's vision model** OCRs and parses the ingredient list.
3. Every ingredient is matched against a **ChromaDB vector store of 3,175 EFSA-evaluated food substances** (Retrieval-Augmented Generation) to ground the analysis in real regulatory data instead of model guesswork.
4. A second **Groq LLM call** (acting as a "food safety scientist") combines the OCR output + retrieved EFSA context into a full structured analysis: harmful additives, preservatives, per-ingredient safety notes, and nutrition facts.
5. A deterministic **scoring engine** turns that analysis into a 0–100 **Health Score** and a stricter, kid-specific **Kids Score**.
6. Results are rendered as an interactive mobile-first UI with a score dial, harmful/preservative breakdown cards, and a tappable ingredient tag cloud (each tag shows category + safe daily limit on tap).

```
┌──────────────┐     image      ┌──────────────────┐
│   Frontend   │ ─────────────► │  FastAPI backend  │
│ (index.html) │                │  POST /api/analyse│
└──────────────┘                └─────────┬──────────┘
       ▲                                  │
       │ JSON result                      ▼
       │                         1. OCR — Groq Vision (Llama 4 Scout)
       │                         2. RAG  — ChromaDB query (EFSA additives)
       │                         3. Analysis — Groq Text (Llama 3.3 70B)
       │                         4. Scoring — scorer.py (deterministic)
       │                         5. Persist — Supabase (optional, best-effort)
       └─────────────────────────┘
```

## Features

- 📸 **Camera capture & drag-and-drop upload** with live thumbnail preview
- 🔎 **OCR + ingredient parsing** straight from a photo — no manual typing
- 🧪 **EFSA-grounded RAG analysis** — every verdict is cross-checked against a real additive safety database, not just LLM memory
- ⚠️ **Harmful additive detection** with mechanism of harm + safe daily intake limit (EFSA/WHO/FSSAI sourced)
- 🧫 **Preservative breakdown** with concern level (safe / moderate / harmful)
- 🏷️ **Interactive ingredient tag cloud** — tap any ingredient to see its category and safe limit in a floating tooltip
- 💯 **Animated 0–100 Health Score** dial with colour-coded severity
- 👶 **Separate Kids Score** — extra penalties for additives linked to hyperactivity (azo dyes, sodium benzoate, MSG, etc.) and a tighter sugar threshold
- 🥗 **Nutrition extraction** (calories, fat, sugar, salt, protein, fibre per 100g) when visible on the label
- 🏭 **NOVA processing classification** (1 = unprocessed → 4 = ultra-processed)
- ✅ **Good points & overall concerns** summary, plus a one-line plain-English verdict
- 🧪 **Mock mode** — flip one flag in `index.html` to develop the entire UI against realistic fake data with zero backend calls
- 🗄️ **Optional scan history** persisted to Supabase (Postgres) for future history/analytics features

## Tech stack

| Layer | Technology |
|---|---|
| **Frontend (shipped UI)** | Self-contained, mobile-first vanilla HTML/CSS/JS (`index.html`) — no framework runtime needed to view it |
| **Frontend tooling** | Vite 6, React 19, TypeScript, Tailwind CSS 4 *(scaffolded for future use — see [Notes](#notes--known-issues))* |
| **Backend API** | FastAPI + Uvicorn |
| **Vision OCR** | Groq — `meta-llama/llama-4-scout-17b-16e-instruct` |
| **Analysis LLM** | Groq — `llama-3.3-70b-versatile` |
| **Vector store / RAG** | ChromaDB (persistent, local) |
| **Embeddings** | `sentence-transformers` — `all-MiniLM-L6-v2` |
| **Knowledge base** | EFSA OpenFoodTox export (3,175 substances) + optional Open Food Facts India subset |
| **Persistence** | Supabase (Postgres) via `psycopg2`, best-effort/non-blocking |
| **Backend hosting** | Render (`render.yaml` included) |

## Project structure

```
LabelLens/
├── index.html              # ← The actual app the user sees (camera, results UI, JS logic)
├── src/                     # React/Vite scaffold (currently not wired into index.html)
│   ├── App.tsx
│   ├── main.tsx
│   └── index.css
├── package.json             # Frontend deps (Vite, React, Tailwind)
├── vite.config.ts
├── tsconfig.json
├── metadata.json            # AI Studio / hosting metadata (camera permission, etc.)
│
├── backend/
│   ├── main.py               # FastAPI app, /health and /api/analyse routes
│   ├── core.py                # Groq client + ChromaDB client setup
│   ├── ocr.py                  # Vision OCR — image → raw ingredient JSON
│   ├── retriever.py            # ChromaDB similarity search over EFSA additives
│   ├── analyzer.py             # Main LLM analysis (OCR + RAG context → full result)
│   ├── scorer.py               # Deterministic Health Score / Kids Score engine
│   ├── e_number_map.py          # E-number → canonical substance name lookup
│   ├── db.py                    # Supabase scan persistence
│   ├── requirements.txt
│   └── render.yaml             # Render deployment config
│
├── data/
│   ├── efsa_food_substances.json   # Source data for the EFSA knowledge base
│   ├── ingest_efsa.py               # One-time script: embeds EFSA data → ChromaDB
│   ├── ingest_off.py                 # Optional: Open Food Facts India subset → ChromaDB
│   └── chroma_db/                     # Committed, pre-built vector store
│
└── requirements.txt          # Root-level Python deps (broader/legacy superset)
```

## Getting started

### Prerequisites

- **Node.js** 18+ and npm
- **Python** 3.10+ (backend was built against 3.11)
- A free **[Groq API key](https://console.groq.com)** (used for both OCR and analysis)
- *(Optional)* A **Supabase** project if you want scan history persisted

### 1. Clone the repo

```bash
git clone https://github.com/UKaran2811/LabelLens.git
cd LabelLens
```

### 2. Backend setup

```bash
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pip install groq                                     # see Notes — not yet pinned in requirements.txt

cp .env.example .env        # then fill in GROQ_API_KEY (see Environment variables below)
```

The repo already ships a **pre-built ChromaDB knowledge base** at `data/chroma_db/`, so you can skip straight to running the server. If you want to rebuild it from scratch:

```bash
# from the data/ directory — defaults expect this cwd
cd ../data
python ingest_efsa.py                 # embeds all 3,175 EFSA substances (~few minutes)

# optional — Open Food Facts India product subset (not yet wired into retrieval)
python ingest_off.py --fetch
python ingest_off.py --ingest
```

Run the API:

```bash
cd ../backend
uvicorn main:app --reload
```

The API will be live at `http://localhost:8000`. Check it with:

```bash
curl http://localhost:8000/health
```

### 3. Frontend setup

```bash
# from the repo root
npm install
npm run dev
```

This serves `index.html` at `http://localhost:3000`, which talks to the backend via the `BACKEND_URL` constant defined inline near the top of `index.html`'s `<script>` block (defaults to `http://localhost:8000`). Update that constant before deploying to production.

> 💡 **No backend yet?** Open `index.html` and set `const USE_MOCK = true;` to develop and test the entire UI against realistic mock data, with zero network calls.

## Environment variables

### `backend/.env`

| Variable | Required | Description |
|---|---|---|
| `GROQ_API_KEY` | ✅ | Groq API key — powers both the vision OCR and the text analysis |
| `CHROMA_DB_PATH` | – | Path to the ChromaDB store. Default `../data/chroma_db` |
| `ALLOWED_ORIGINS` | – | Comma-separated CORS origins (e.g. your deployed frontend URL) |
| `SUPABASE_DB_URL` | – | Postgres connection string for scan persistence. App works fine without it (failures are silent) |

### Root `.env.local` (frontend / hosting scaffold)

| Variable | Required | Description |
|---|---|---|
| `GEMINI_API_KEY` | – | Legacy from the original AI Studio scaffold; **not used by the current Groq-based backend or by `index.html`** |
| `APP_URL` | – | Injected automatically when hosted via AI Studio / Cloud Run |

## API reference

### `GET /health`

Liveness check.

```json
{ "status": "ok", "service": "LabelLens API", "version": "2.0" }
```

### `POST /api/analyse`

Multipart form upload, field name `image`. Returns a full `AnalysisResult`.

**Request**

```bash
curl -X POST http://localhost:8000/api/analyse \
  -F "image=@label.jpg"
```

**Response (abridged)**

```json
{
  "health_score": 42,
  "kids_score": 28,
  "summary": "This snack contains several synthetic additives and a preservative linked to hyperactivity in children.",
  "kids_verdict": "Not recommended for regular consumption by children.",
  "nutrition_per_100g": { "energy_kcal": 480, "sugars_g": 22, "salt_g": 1.1 },
  "nova_group": 4,
  "harmful_additives": [
    {
      "name": "Tartrazine",
      "e_number": "E102",
      "why_harmful": "Synthetic azo dye linked to hyperactivity and allergic reactions...",
      "safe_limit_per_day": "7.5 mg/kg body weight",
      "kids_concern": true
    }
  ],
  "preservatives": [ { "name": "Sodium Benzoate", "e_number": "E211", "concern_level": "moderate" } ],
  "ingredients": [ { "name": "Refined wheat flour", "category": "Base ingredient", "concern_level": "safe" } ],
  "overall_concerns": ["High sugar content", "Contains synthetic colours"],
  "good_points": ["No trans fats"]
}
```

## How the Health Score works

`backend/scorer.py` computes a fully deterministic score (no LLM involved) so results are reproducible:

- Starts at **100**
- **−18** per confirmed harmful additive, **−6** per moderate-concern additive
- **−14 / −5** for harmful / moderate preservatives
- Threshold-based penalties for sugar, salt, fat, and saturated fat per 100g (WHO guidelines)
- **NOVA processing penalty**: 0 (unprocessed) → 16 (ultra-processed)
- **−5** if the ingredient list has more than 10 items
- **+8 "clean label" bonus** if there are zero harmful additives or preservatives
- `score_for_kids()` builds on this with extra penalties for additives linked to childhood hyperactivity (azo dyes, sodium benzoate, MSG, BHA/BHT/TBHQ, artificial sweeteners, caffeine) and a tighter sugar cutoff

## Deployment

- **Backend** — `backend/render.yaml` deploys the FastAPI app to [Render](https://render.com)'s free tier directly from this repo. Set `GROQ_API_KEY`, `SUPABASE_DB_URL`, and `ALLOWED_ORIGINS` as environment secrets in the Render dashboard.
- **Frontend** — `index.html` is fully static once built (`npm run build`) and can be hosted anywhere that serves static files (Vercel, Netlify, Cloud Run, GitHub Pages, etc.). Remember to point `BACKEND_URL` at your deployed Render URL.

## Notes / known issues

A few housekeeping items worth fixing before this goes further:

- 🔴 **Rotate your API keys.** `testapi.py` and `backend/.env.example` currently contain real-looking Gemini/Groq keys committed to git history. Treat both as compromised, rotate them in the Groq/Google consoles, remove `testapi.py` from the repo, and scrub them from history (e.g. `git filter-repo`) before making the repo public-facing.
- `backend/requirements.txt` is missing the `groq` package even though `backend/core.py` imports it — installs will fail until it's added (and the package versions there look out of date vs. the root `requirements.txt`).
- There are two committed ChromaDB folders: `chroma_db/` (repo root) and `data/chroma_db/` (the one actually used, per `CHROMA_DB_PATH`). The root-level one looks like a stray local artifact and can likely be deleted.
- `src/App.tsx` is currently an empty stub — the real UI lives entirely in `index.html` and isn't connected to the Vite/React scaffold. Worth clarifying in-repo whether the React setup is for a future rewrite or can be removed.
- `data/ingest_off.py` populates a `products` collection in ChromaDB, but `backend/retriever.py` only ever queries the `additives` collection — Open Food Facts data isn't wired into the analysis pipeline yet.
- No `LICENSE` file is currently present — add one (MIT is a common default for small open projects) if you want others to be able to use/fork this confidently.


## Contributing

UKaran2811
ronakbharodiya123-dev
