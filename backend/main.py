import os
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Any

from ocr import extract_ingredients
from retriever import query_additives
from analyzer import build_analysis
from scorer import compute_health_score, score_for_kids
from db import save_scan

app = FastAPI(title="LabelLens API", version="2.0.0")

ALLOWED_ORIGINS = os.getenv(
    "ALLOWED_ORIGINS",
    "http://localhost:5173,http://localhost:3000"
).split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Response schema ──────────────────────────────────────────────────
class Nutrition(BaseModel):
    energy_kcal: Optional[float] = None
    fat_g: Optional[float] = None
    saturated_fat_g: Optional[float] = None
    carbohydrates_g: Optional[float] = None
    sugars_g: Optional[float] = None
    protein_g: Optional[float] = None
    salt_g: Optional[float] = None
    sodium_mg: Optional[float] = None
    fibre_g: Optional[float] = None

class Ingredient(BaseModel):
    name: str
    category: str
    safe_limit: str
    concern_level: str
    kids_safe: Optional[bool] = True
    note: Optional[str] = None

class HarmfulAdditive(BaseModel):
    name: str
    e_number: Optional[str] = None
    why_harmful: str
    safe_limit_per_day: str
    kids_concern: Optional[bool] = False
    kids_note: Optional[str] = None

class Preservative(BaseModel):
    name: str
    e_number: Optional[str] = None
    concern_level: str
    note: str
    safe_limit_per_day: Optional[str] = None

class AnalysisResult(BaseModel):
    health_score: int
    kids_score: int
    summary: str
    kids_verdict: Optional[str] = None
    nutrition_per_100g: Optional[Nutrition] = None
    harmful_additives: List[HarmfulAdditive]
    preservatives: List[Preservative]
    ingredients: List[Ingredient]
    nova_group: Optional[int] = None
    overall_concerns: Optional[List[str]] = None
    good_points: Optional[List[str]] = None


# ── Routes ───────────────────────────────────────────────────────────
@app.get("/health")
def health_check():
    return {"status": "ok", "service": "LabelLens API", "version": "2.0"}


@app.post("/api/analyse", response_model=AnalysisResult)
async def analyse(image: UploadFile = File(...)):
    image_bytes = await image.read()
    if not image_bytes:
        raise HTTPException(status_code=400, detail="Empty image file")

    # 1. OCR
    ocr_result = extract_ingredients(image_bytes, image.content_type)
    if ocr_result.get("error"):
        raise HTTPException(status_code=422, detail=ocr_result["error"])

    # 2. RAG — query ChromaDB for additive knowledge
    all_ingredients_text = ", ".join(
        [i.get("name", "") for i in ocr_result.get("ingredients", [])]
    )
    rag_chunks = query_additives(all_ingredients_text, n_results=10)

    # 3. Full analysis via Groq LLM
    result = build_analysis(ocr_result, rag_chunks)

    # 4. Compute health scores
    result["health_score"] = compute_health_score(result)
    result["kids_score"]   = score_for_kids(result)

    # 5. Save to Supabase (silent fail)
    try:
        save_scan(result)
    except Exception:
        pass

    return result