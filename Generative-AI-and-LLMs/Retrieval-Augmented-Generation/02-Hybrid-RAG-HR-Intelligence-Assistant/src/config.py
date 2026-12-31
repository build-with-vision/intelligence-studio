import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "database" / "hr_database.db"
PDF = ROOT / "data" / "Northbridge Data Ltd Employee Handbook.pdf"
INDEX = ROOT / "database" / "chroma_db"
AS_OF = "2027-12-31"  # Fixed fictional reporting date for reproducible examples.
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "gemini-embedding-2")
GENERATION_MODEL = os.getenv("GENERATION_MODEL", "models/gemini-3.5-flash-lite")

def make_client(api_key=None):
    from openai import OpenAI
    from getpass import getpass
    key = api_key or os.getenv("GEMINI_API_KEY") or getpass("Gemini API key: ")
    if not key.strip():
        raise ValueError("Gemini API key is required.")
    return OpenAI(base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
                  api_key=key, timeout=30, max_retries=1)
