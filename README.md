# AI Interview Preparation System

An end-to-end NLP/ML system that analyzes a candidate's resume against a job
description, identifies skill gaps, generates tailored interview questions,
evaluates answers using semantic similarity, and produces a personalized
readiness score with study recommendations.

> Built as a phased, real-world-style software project — not a single
> notebook. Each phase is an independently testable module.

---

## Problem Statement

Candidates preparing for interviews often don't know:
- Whether their resume matches a job description.
- Which skills they're missing.
- What interview questions to expect.
- How well their answers compare to an ideal answer.

This system solves all four by combining classic NLP, embeddings, and a
lightweight rule-based generation/scoring layer into one pipeline.

---

## Architecture

See [`docs/architecture.md`](docs/architecture.md) for the full breakdown and
a Mermaid flow diagram. Summary:

```
Resume + JD  →  Parse & Clean  →  Extract Skills  →  Match & Find Gaps
                                                             │
                                                             ▼
                                            Generate Interview Questions
                                                             │
                                                             ▼
                              Candidate Answers  →  Evaluate (semantic sim.)
                                                             │
                                                             ▼
                                    Aggregate → Readiness Score + Recommendations
                                                             │
                                                             ▼
                                              Flask API / UI (Phase 6)
```

---

## Tech Stack

| Layer | Tools |
|---|---|
| Backend | Python, Flask |
| ML | scikit-learn (scoring/weighting logic) |
| NLP | NLTK, spaCy, Sentence-Transformers, Hugging Face Transformers |
| Database | SQLite (default) / MongoDB (optional) |
| Deployment | Render |

---

## Project Structure

```
ai-interview-prep/
├── app/                          # Phase 6: Flask app
│   ├── main.py                   # Routes / REST API
│   ├── templates/index.html      # Minimal demo UI
│   └── static/                   # CSS + JS for the demo UI
├── src/
│   ├── phase1_resume_parser/     # Resume text extraction + NLP preprocessing
│   │   ├── parser.py
│   │   └── preprocessor.py
│   ├── phase2_skill_matching/    # Skill extraction + Resume-JD matching
│   │   ├── skill_extractor.py
│   │   └── jd_matcher.py
│   ├── phase3_question_generation/
│   │   └── question_generator.py
│   ├── phase4_answer_evaluation/
│   │   └── evaluator.py
│   ├── phase5_readiness_score/
│   │   └── scorer.py
│   └── database/
│       └── db.py                 # SQLite schema + helpers
├── data/
│   ├── skills_taxonomy.json      # Curated skill list used by Phase 2
│   ├── sample_resumes/
│   └── sample_jds/
├── tests/                        # Per-module unit tests (pytest)
├── docs/
│   ├── architecture.md           # Diagram + design rationale
│   └── resume_bullets.md         # Ready-to-use resume bullet points
├── config.py                     # Central config (model names, weights, paths)
├── requirements.txt
└── README.md
```

---

## Roadmap / Build Plan

**Phases (what gets built):**

| Phase | Deliverable | Status |
|---|---|---|
| 1 | Resume parser + NLP preprocessing | ✅ Implemented |
| 2 | Skill extraction + Resume–JD matching | ✅ Implemented |
| 3 | Interview question generation | ✅ Implemented (rule-based, LLM-optional) |
| 4 | Answer evaluation via semantic similarity | ✅ Implemented |
| 5 | Readiness score + learning recommendations | ✅ Implemented |
| 6 | Flask frontend + deployment | ✅ Scaffolded (demo UI + REST API) |

**Steps (how it gets built):**

1. R&D and system design ✅
2. Collect datasets, define folder structure ✅
3. Implement one module at a time ✅
4. Test each module independently ✅ (see `tests/`)
5. Integrate the modules ✅ (`app/main.py` wires all 5 phases together)
6. Build the Flask UI ✅ (minimal demo included — see "Next Steps" for what to expand)
7. Deploy the application → see [Deployment](#deployment-render)
8. Write README, architecture diagram, resume bullets ✅ (this file + `docs/`)

---

## Setup

### 1. Clone / open the project and create a virtual environment

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Download required NLP models

```bash
python -m spacy download en_core_web_sm
python -c "import nltk; nltk.download('punkt'); nltk.download('punkt_tab'); nltk.download('stopwords')"
```

> The first run of Sentence-Transformers / Hugging Face modules will also
> download model weights automatically (`all-MiniLM-L6-v2` is small, ~80MB).

### 3. Initialize the database

```bash
python -m src.database.db
```

### 4. Run the app

```bash
python app/main.py
```

Visit `http://localhost:5000` for the demo UI, or call the API directly:

```bash
curl -X POST http://localhost:5000/api/match \
  -H "Content-Type: application/json" \
  -d '{
    "resume_text": "Backend engineer skilled in Python, Flask, Docker.",
    "job_description": "Looking for a Python engineer with Flask, AWS, MongoDB."
  }'
```

### 5. Run tests

```bash
pytest tests/ -v
```

> Note: `test_phase1.py` and `test_phase5.py` are pure-logic tests with no
> heavy ML dependencies and run fast. Tests touching Phase 2/4 (embeddings)
> will download models on first run — expect a slower first pass.

---

## API Reference

| Endpoint | Method | Purpose |
|---|---|---|
| `/api/upload-resume` | POST (multipart) | Upload + parse a resume file |
| `/api/match` | POST (JSON) | Score resume-JD fit, list matched/missing skills |
| `/api/questions` | POST (JSON) | Generate interview questions from a match result |
| `/api/evaluate-answer` | POST (JSON) | Score one candidate answer vs. an ideal answer |
| `/api/readiness` | POST (JSON) | Aggregate final readiness score + recommendations |

Each module also has a `if __name__ == "__main__":` block so you can run it
standalone for quick manual testing, e.g.:

```bash
python -m src.phase2_skill_matching.jd_matcher
```

---

## Deployment (Render)

1. Push this repo to GitHub.
2. On Render: **New → Web Service**, connect the repo.
3. Build command: `pip install -r requirements.txt && python -m spacy download en_core_web_sm`
4. Start command: `gunicorn app.main:app`
5. Add environment variables if using MongoDB (`DB_BACKEND=mongo`, `MONGO_URI=...`).

> Render's free tier has limited RAM — if `transformers`/`torch` push you
> over the limit, either upgrade the instance or drop the optional LLM
> question-generation path (the rule-based path has no such dependency at runtime).

---

## Next Steps / Extension Ideas

- Swap the rule-based question generator for a fine-tuned or prompted LLM
  for more natural phrasing (hook already exists: `generate_llm_question`).
- Add authentication + per-user history/dashboard using the existing
  `candidates` / `sessions` tables.
- Expand `data/skills_taxonomy.json` or replace it with an embedding-based
  open-vocabulary skill extractor for broader coverage.
- Add a speech-to-text front end so candidates can answer out loud.
- Add MongoDB support end-to-end (schema currently defined for SQLite only).

---

## License

MIT — use freely for learning, portfolio, or as a starting point for a
production system.
