# LabelLens — Backend

FastAPI backend. Runs on Render free tier.

## Local dev

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # fill in your keys
uvicorn main:app --reload
```

## Ingest knowledge base (run once)

```bash
# EFSA additives (3,175 docs)
python data/ingest_efsa.py

# Open Food Facts India subset (optional, ~20k products)
python data/ingest_off.py --fetch
python data/ingest_off.py --ingest
```

After ingest, commit `data/chroma_db/` so Render has it on deploy.

## Endpoints

- `GET  /health` — liveness check
- `POST /api/analyse` — multipart image → AnalysisResult JSON
