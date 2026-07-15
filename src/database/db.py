"""
Database layer (SQLite by default; swap to MongoDB by setting
DB_BACKEND=mongo in the environment — see config.py).

Kept intentionally simple: three tables covering the core entities
(candidates, sessions, answers). Extend as the Flask app grows.
"""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import datetime
from typing import Iterator

from config import SQLITE_PATH

SCHEMA = """
CREATE TABLE IF NOT EXISTS candidates (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    email TEXT,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    candidate_id INTEGER NOT NULL,
    job_description TEXT NOT NULL,
    resume_text TEXT NOT NULL,
    skill_match_score REAL,
    readiness_score REAL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (candidate_id) REFERENCES candidates (id)
);

CREATE TABLE IF NOT EXISTS answers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id INTEGER NOT NULL,
    question TEXT NOT NULL,
    candidate_answer TEXT NOT NULL,
    ideal_answer TEXT,
    score REAL,
    feedback TEXT,
    created_at TEXT NOT NULL,
    FOREIGN KEY (session_id) REFERENCES sessions (id)
);
"""


@contextmanager
def get_connection() -> Iterator[sqlite3.Connection]:
    conn = sqlite3.connect(SQLITE_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    with get_connection() as conn:
        conn.executescript(SCHEMA)


def create_candidate(name: str, email: str) -> int:
    with get_connection() as conn:
        cur = conn.execute(
            "INSERT INTO candidates (name, email, created_at) VALUES (?, ?, ?)",
            (name, email, datetime.utcnow().isoformat()),
        )
        return cur.lastrowid


def create_session(candidate_id: int, jd: str, resume_text: str, skill_match_score: float) -> int:
    with get_connection() as conn:
        cur = conn.execute(
            """INSERT INTO sessions
               (candidate_id, job_description, resume_text, skill_match_score, created_at)
               VALUES (?, ?, ?, ?, ?)""",
            (candidate_id, jd, resume_text, skill_match_score, datetime.utcnow().isoformat()),
        )
        return cur.lastrowid


def save_answer(session_id: int, question: str, candidate_answer: str,
                 ideal_answer: str, score: float, feedback: str) -> int:
    with get_connection() as conn:
        cur = conn.execute(
            """INSERT INTO answers
               (session_id, question, candidate_answer, ideal_answer, score, feedback, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (session_id, question, candidate_answer, ideal_answer, score, feedback,
             datetime.utcnow().isoformat()),
        )
        return cur.lastrowid


def update_session_readiness(session_id: int, readiness_score: float) -> None:
    with get_connection() as conn:
        conn.execute(
            "UPDATE sessions SET readiness_score = ? WHERE id = ?",
            (readiness_score, session_id),
        )


if __name__ == "__main__":
    init_db()
    print(f"Database initialized at {SQLITE_PATH}")
