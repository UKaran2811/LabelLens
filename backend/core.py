import os
import chromadb
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

# ── Groq ────────────────────────────────────────
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise EnvironmentError("GROQ_API_KEY not set in .env")

groq_client = Groq(api_key=GROQ_API_KEY)

# Vision model for OCR (image understanding)
GROQ_VISION_MODEL = "meta-llama/llama-4-scout-17b-16e-instruct"
# Text model for analysis
GROQ_TEXT_MODEL   = "llama-3.3-70b-versatile"

# ── ChromaDB ────────────────────────────────────
CHROMA_DB_PATH = os.getenv("CHROMA_DB_PATH", "../data/chroma_db")
chroma_client = chromadb.PersistentClient(path=CHROMA_DB_PATH)