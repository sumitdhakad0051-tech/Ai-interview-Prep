"""
Central configuration for the AI Interview Preparation System.
All modules should read settings from here instead of hardcoding values.
"""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# ---- Database ----
DB_BACKEND = os.getenv("DB_BACKEND", "sqlite")          # "sqlite" or "mongo"
SQLITE_PATH = BASE_DIR / "data" / "app.db"
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
MONGO_DB_NAME = os.getenv("MONGO_DB_NAME", "interview_prep")

# ---- NLP models ----
SPACY_MODEL = "en_core_web_sm"
SENTENCE_TRANSFORMER_MODEL = "all-MiniLM-L6-v2"          # fast + good enough for similarity
QUESTION_GEN_MODEL = "google/flan-t5-base"               # swappable for a bigger model later

# ---- File uploads ----
UPLOAD_DIR = BASE_DIR / "data" / "uploads"
ALLOWED_RESUME_EXTENSIONS = {".pdf", ".docx", ".txt"}

# ---- Skills taxonomy ----
SKILLS_TAXONOMY_PATH = BASE_DIR / "data" / "skills_taxonomy.json"

# ---- Scoring weights (Phase 5) ----
READINESS_WEIGHTS = {
    "skill_match": 0.4,
    "answer_quality": 0.5,
    "coverage": 0.1,
}

os.makedirs(UPLOAD_DIR, exist_ok=True)
