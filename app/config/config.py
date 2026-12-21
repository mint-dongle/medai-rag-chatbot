"""Runtime configuration, read from environment variables only.

Secrets are never hard-coded. Copy ``.env.example`` to ``.env`` locally and
fill in your own values; ``.env`` is gitignored.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env")

# Groq
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant").strip() or "llama-3.1-8b-instant"

# Flask
FLASK_SECRET_KEY = os.getenv("FLASK_SECRET_KEY", "").strip()

# Local data (all regenerable / user-supplied, gitignored)
DB_FAISS_PATH = os.getenv("DB_FAISS_PATH", str(BASE_DIR / "vectorstore" / "db_faiss"))
DATA_PATH = os.getenv("DATA_PATH", str(BASE_DIR / "data"))
CHAT_HISTORY_DB = os.getenv(
    "CHAT_HISTORY_DB", str(BASE_DIR / "instance" / "chat_history.db")
)

CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "450"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "50"))
EMBEDDING_MODEL = os.getenv(
    "EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2"
)
