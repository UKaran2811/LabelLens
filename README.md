
# 🏷️ LabelLens

**Point your camera at a food label. Get a science-backed safety verdict in seconds.**

An AI pipeline that OCRs ingredient lists from label photos, cross-references every additive against EFSA safety data, and returns a structured health analysis — including a dedicated verdict for kids.

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-007ACC?style=for-the-badge&logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![ChromaDB](https://img.shields.io/badge/ChromaDB-vector--store-6E56CF?style=for-the-badge)](https://www.trychroma.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](LICENSE)

</div>

---

## 📖 Table of Contents

- [What it does](#-what-it-does)
- [How it works](#-how-it-works)
- [Tech stack](#-tech-stack)
- [Project structure](#-project-structure)
- [Getting started](#-getting-started)
- [API](#-api)
- [Design notes](#-design-notes)
- [Roadmap](#-roadmap)
- [Credits](#-credits)

---

## 🔍 What it does

Most people can't parse an ingredients label — E-numbers, additive names, and health claims aren't written for consumers. LabelLens closes that gap:

- 📸 **Snap a photo** of any packaged food label
- 🧠 **AI reads it** — full ingredient extraction, including E-numbers and partial/blurry text
- 🔬 **Cross-checked against EFSA data** — 3,175+ substances from the EFSA OpenFoodTox dataset, not model guesswork
- ⚠️ **Flags real concerns** — harmful additives, preservative interactions (e.g. sodium benzoate + Vitamin C → benzene risk), trans fats, artificial dyes
- 👶 **Kids-specific verdict** — separate scoring for child safety, since safe adult limits often aren't safe limits for children
- 🥗 **Full nutrition breakdown** — per-100g macros, NOVA processing classification

## ⚙️ How it works

```mermaid
flowchart LR
    A[📷 Label photo] --> B[Vision LLM: OCR]
    B --> C{Ingredients + E-numbers extracted}
    C --> D[ChromaDB: EFSA vector search]
    D --> E[Text LLM: Safety analysis]
    C --> E
    E --> F[📊 Structured report]
    F --> G[React frontend]
```

1. **OCR** — a vision-capable LLM reads the label image and returns structured JSON (raw text, ingredient names, E-numbers, categories). Runs on OpenRouter with automatic fallback across multiple free vision models, so a single saturated provider doesn't take the pipeline down.
2. **Normalisation** — recognised E-numbers are mapped to canonical substance names.
3. **Retrieval** — each ingredient queries a ChromaDB vector store built from the EFSA OpenFoodTox dataset, pulling back the most relevant toxicology/safety data.
4. **Analysis** — a text LLM (Groq) combines the OCR output and retrieved EFSA context into one structured report: harmful additives, preservatives, nutrition, NOVA group, and a kids' verdict.
5. **Frontend** renders it.

## 🧰 Tech stack

| Layer | Choice |
|---|---|
| Backend | Python, FastAPI |
| Vision / OCR | OpenRouter (free-tier vision models, e.g. `google/gemma-4-31b-it:free`) with automatic model fallback |
| Text analysis | Groq (`openai/gpt-oss-120b`) |
| Vector store | ChromaDB, self-hosted |
| Embeddings | `sentence-transformers` (`all-MiniLM-L6-v2`) |
| Safety data | EFSA OpenFoodTox dataset — 3,175+ substances |
| Persistence | Supabase |
| Frontend | React + Vite + TypeScript |

## 📁 Project structure

```
labellens/
├── backend/
│   ├── main.py            # FastAPI app, routes
│   ├── core.py             # API clients (Groq, OpenRouter), ChromaDB client, model config
│   ├── ocr.py               # Vision/OCR: image → structured ingredient JSON
│   ├── analyzer.py          # Text LLM: OCR + RAG context → full safety analysis
│   ├── retriever.py         # ChromaDB queries against the EFSA additives collection
│   ├── embedder.py          # Embedding generation (sentence-transformers)
│   ├── e_number_map.py      # E-number → canonical substance name mapping
│   ├── db.py                # Supabase persistence
│   ├── scorer.py            # Health scoring logic
│   └── requirements.txt
├── src/                      # React frontend
├── chroma_db/                # Persisted vector store
├── data/                     # EFSA OpenFoodTox source data
└── .env.example
```

## 🚀 Getting started

### Backend

```bash
cd backend
python -m venv .venv-data

# Windows
.venv-data\Scripts\activate
# macOS/Linux
source .venv-data/bin/activate

pip install -r requirements.txt
```

Create `backend/.env` (see `.env.example`):

```env
GROQ_API_KEY=your_groq_key
OPENROUTER_API_KEY=your_openrouter_key
CHROMA_DB_PATH=../data/chroma_db
```

| Key | Get it free at |
|---|---|
| `GROQ_API_KEY` | [console.groq.com](https://console.groq.com) |
| `OPENROUTER_API_KEY` | [openrouter.ai/keys](https://openrouter.ai/keys) — no card required |

Run it:

```bash
uvicorn main:app --reload
```

### Frontend

```bash
cd src
npm install
npm run dev
```

## 🔌 API

**`POST /api/analyse`**

Accepts a multipart image upload, returns the full structured analysis.

```json
{
  "summary": "2-sentence plain-English verdict...",
  "nutrition_per_100g": { "energy_kcal": 410, "sugars_g": 12.4, "...": "..." },
  "harmful_additives": [ { "name": "...", "e_number": "E102", "why_harmful": "...", "kids_concern": true } ],
  "preservatives": [ { "name": "...", "concern_level": "moderate" } ],
  "ingredients": [ { "name": "...", "category": "Synthetic colour", "concern_level": "harmful" } ],
  "nova_group": 4,
  "overall_concerns": ["..."],
  "good_points": ["..."],
  "kids_verdict": "..."
}
```

## 🧠 Design notes

- **Two providers, deliberately.** OCR (image input) runs on OpenRouter; text analysis runs on Groq. Splitting the workload avoids stacking both jobs onto one provider's rate limit.
- **Model fallback, not a single point of failure.** The OCR call carries a priority list of free vision models — if one is rate-limited upstream, OpenRouter automatically retries the next.
- **RAG over guesswork.** Additive safety claims are grounded in retrieved EFSA OpenFoodTox data rather than relying on the LLM's parametric knowledge alone.
- Free-tier model availability shifts over time — check `console.groq.com/docs/deprecations` and `openrouter.ai/models` if you hit a `model_not_found` or `rate_limit_exceeded` error.

## 🗺️ Roadmap

- [ ] Barcode lookup as an alternative to photo OCR
- [ ] Historical scan log per user (Supabase-backed)
- [ ] Allergen-specific filtering
- [ ] Multi-language label support

## 🙌 Credits

Built by **[Karan Uchadiya](https://karanuchadiya.netlify.app)** and **Ronak Bharodiya** during the MicraSquare internship.

## 📄 License

MIT