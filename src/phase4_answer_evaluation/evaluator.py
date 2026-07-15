"""
Phase 4 — Answer Evaluation
------------------------------
Scores a candidate's spoken/typed answer against an ideal/reference answer
using semantic similarity (Sentence-Transformers embeddings), plus a
keyword-coverage check so the score isn't purely "vibes-based" similarity.

Returns a breakdown, not just one number, so the UI can show the candidate
*why* they scored what they did.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from typing import List

from sentence_transformers import SentenceTransformer, util

from config import SENTENCE_TRANSFORMER_MODEL
from src.phase1_resume_parser.preprocessor import tokenize_and_lemmatize


@lru_cache(maxsize=1)
def _load_embedder() -> SentenceTransformer:
    return SentenceTransformer(SENTENCE_TRANSFORMER_MODEL)


@dataclass
class AnswerEvaluation:
    semantic_similarity: float   # 0-1
    keyword_coverage: float      # 0-1
    final_score: float           # 0-100
    feedback: str
    missing_keywords: List[str]


def _semantic_score(candidate_answer: str, ideal_answer: str) -> float:
    model = _load_embedder()
    emb = model.encode([candidate_answer, ideal_answer], convert_to_tensor=True)
    score = util.cos_sim(emb[0], emb[1]).item()
    return max(0.0, min(1.0, score))


def _keyword_coverage(candidate_answer: str, ideal_answer: str) -> tuple[float, List[str]]:
    ideal_tokens = set(tokenize_and_lemmatize(ideal_answer))
    candidate_tokens = set(tokenize_and_lemmatize(candidate_answer))

    if not ideal_tokens:
        return 1.0, []

    covered = ideal_tokens & candidate_tokens
    missing = sorted(ideal_tokens - candidate_tokens)
    return len(covered) / len(ideal_tokens), missing


def _feedback_from_score(score: float) -> str:
    if score >= 85:
        return "Strong answer — covers the key concepts clearly and accurately."
    if score >= 65:
        return "Good answer, but missing some depth or key terms. Review the gaps below."
    if score >= 40:
        return "Partial answer — you're on the right track but missing important concepts."
    return "This answer needs significant improvement. Consider reviewing this topic before your interview."


def evaluate_answer(
    candidate_answer: str,
    ideal_answer: str,
    semantic_weight: float = 0.7,
    keyword_weight: float = 0.3,
) -> AnswerEvaluation:
    semantic = _semantic_score(candidate_answer, ideal_answer)
    coverage, missing_keywords = _keyword_coverage(candidate_answer, ideal_answer)

    final = (semantic_weight * semantic + keyword_weight * coverage) * 100

    return AnswerEvaluation(
        semantic_similarity=round(semantic, 3),
        keyword_coverage=round(coverage, 3),
        final_score=round(final, 1),
        feedback=_feedback_from_score(final),
        missing_keywords=missing_keywords[:10],
    )


if __name__ == "__main__":
    ideal = "REST APIs use HTTP methods like GET, POST, PUT, DELETE to perform CRUD operations on resources, and are stateless."
    candidate = "REST APIs use HTTP requests to get and update data, and each request is independent of the others."

    result = evaluate_answer(candidate, ideal)
    print(result)
