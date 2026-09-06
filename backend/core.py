import os
import chromadb
from groq import Groq
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

# --- Groq (text analysis)
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise EnvironmentError("GROQ_API_KEY not set in .env")

groq_client = Groq(api_key=GROQ_API_KEY)

# Text model for analysis
GROQ_TEXT_MODEL = "openai/gpt-oss-120b"

# --- OpenRouter (vision / OCR)
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
if not OPENROUTER_API_KEY:
    raise EnvironmentError("OPENROUTER_API_KEY not set in .env")

openrouter_client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=OPENROUTER_API_KEY,
)

# Vision model for OCR (image understanding) — free tier, no per-request output cap
OPENROUTER_VISION_MODEL = "google/gemma-4-31b-it:free"

# --- ChromaDB
CHROMA_DB_PATH = os.getenv("CHROMA_DB_PATH", "../data/chroma_db")
chroma_client = chromadb.PersistentClient(path=CHROMA_DB_PATH)