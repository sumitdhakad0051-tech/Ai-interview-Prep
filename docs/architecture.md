# System Architecture

## High-Level Flow

```mermaid
flowchart TD
    A[Candidate] -->|Uploads Resume| B(Phase 1: Resume Parser)
    A -->|Pastes Job Description| C(Phase 1: JD Preprocessing)
    B --> D[Cleaned & Sectioned Resume Text]
    C --> E[Cleaned JD Text]

    D --> F(Phase 2: Skill Extraction)
    E --> F
    F --> G(Phase 2: Resume-JD Matcher)
    G --> H[Match Score + Matched/Missing Skills]

    H --> I(Phase 3: Question Generator)
    I --> J[Skill / Gap / Behavioral Questions]

    J --> K[Candidate Answers Questions]
    K --> L(Phase 4: Answer Evaluator)
    L --> M[Per-Question Score + Feedback]

    H --> N(Phase 5: Readiness Scorer)
    M --> N
    N --> O[Readiness Score + Recommendations]

    O --> P(Phase 6: Flask UI / API)
    P --> A

    subgraph Storage
        Q[(SQLite / MongoDB)]
    end
    G -.-> Q
    L -.-> Q
    N -.-> Q
```

## Module Responsibilities

| Phase | Module | Responsibility | Key Libraries |
|-------|--------|-----------------|----------------|
| 1 | `src/phase1_resume_parser/parser.py` | Extract text from PDF/DOCX/TXT, split into sections | pdfplumber, python-docx |
| 1 | `src/phase1_resume_parser/preprocessor.py` | Clean text, tokenize, lemmatize, sentence split | spaCy, NLTK |
| 2 | `src/phase2_skill_matching/skill_extractor.py` | Extract taxonomy-based skills via phrase matching | spaCy PhraseMatcher |
| 2 | `src/phase2_skill_matching/jd_matcher.py` | Score resume-JD fit (skill overlap + semantic similarity) | Sentence-Transformers |
| 3 | `src/phase3_question_generation/question_generator.py` | Generate skill / gap / behavioral questions | Rule templates, optional Hugging Face model |
| 4 | `src/phase4_answer_evaluation/evaluator.py` | Score candidate answers vs. ideal answers | Sentence-Transformers |
| 5 | `src/phase5_readiness_score/scorer.py` | Aggregate all signals into one readiness score | scikit-learn-style weighted scoring |
| 6 | `app/main.py` | REST API + demo UI tying everything together | Flask |

## Data Flow Summary

1. **Input**: Resume file (PDF/DOCX/TXT) + Job Description text.
2. **Phase 1** extracts and cleans raw text into structured sections.
3. **Phase 2** extracts skills from both documents and computes a match score
   using a blend of exact skill overlap and semantic (embedding) similarity.
4. **Phase 3** turns the match result into a structured interview question set.
5. **Phase 4** scores each candidate answer against a reference/ideal answer.
6. **Phase 5** blends the Phase 2 match score and Phase 4 answer scores into
   one **Readiness Score (0-100)** with prioritized study recommendations.
7. **Phase 6** exposes all of this through a Flask REST API and a minimal
   web UI, with results persisted in SQLite (or MongoDB).

## Why this design

- **Modular by phase**: each phase is a standalone, independently testable
  Python package with no hidden coupling — you can unit test Phase 4 without
  ever touching Flask or the database.
- **Taxonomy-driven skill extraction**: precision over recall for a fairly
  closed-set problem (tech skills), instead of relying purely on NER, which
  is noisier for this use case.
- **Weighted hybrid scoring** (keyword + semantic) throughout, so the system
  isn't fooled by keyword stuffing, but also doesn't over-trust embeddings
  on short technical answers where exact terminology matters.
- **Swappable models**: `config.py` centralizes model names, so upgrading
  from `all-MiniLM-L6-v2` to a larger embedding model, or from rule-based
  to LLM-based question generation, is a one-line change.
