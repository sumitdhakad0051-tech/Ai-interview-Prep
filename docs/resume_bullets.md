# Resume Bullet Points

Use/adapt these depending on the audience (SWE role vs. ML/NLP-focused role).

## Concise (general SWE resume)

- Built an **AI-powered Interview Preparation System** (Python, Flask, spaCy,
  Sentence-Transformers) that parses resumes/job descriptions, computes a
  skill-gap match score, generates tailored interview questions, and scores
  candidate answers using semantic similarity — reducing manual interview
  prep research time.

## Detailed (ML/NLP-focused resume)

- Designed and implemented an end-to-end **NLP pipeline** to extract and
  normalize skills from unstructured resume/JD text using spaCy PhraseMatcher
  against a custom skills taxonomy, achieving high-precision skill matching
  without relying on noisy general-purpose NER.
- Built a hybrid **resume-to-job-description matching engine** combining
  exact skill overlap with Sentence-Transformer embedding similarity
  (cosine similarity on `all-MiniLM-L6-v2`), surfacing missing skills to
  guide candidate preparation.
- Developed an **automated answer-evaluation module** that scores free-text
  interview answers against reference answers using semantic similarity and
  keyword coverage, providing structured, explainable feedback instead of a
  single opaque score.
- Aggregated multi-signal scoring (skill match, answer quality, coverage)
  into a single weighted **readiness score**, with a rule-based recommendation
  engine that prioritizes the candidate's weakest skill areas.
- Shipped a full-stack **Flask REST API + web UI**, backed by SQLite,
  covering resume upload, JD matching, question generation, and answer
  evaluation end-to-end; deployed on Render.

## One-liner (for a portfolio / LinkedIn "Projects" section)

- **AI Interview Prep System** — NLP-powered tool that matches resumes to
  job descriptions, generates custom interview questions, and evaluates
  answers using semantic similarity. [Python, Flask, spaCy, Sentence-Transformers]
