"""
Phase 2 — Resume <-> Job Description Matching
------------------------------------------------
Combines two signals to score how well a resume matches a JD:

1. Exact/taxonomy skill overlap (interpretable, good for "missing skills" list)
2. Semantic similarity of the full texts via Sentence-Transformers embeddings
   (catches paraphrased/related experience that keyword matching misses)

The final match score is a weighted blend of both.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from functools import lru_cache
from typing import List, Set

from sentence_transformers import SentenceTransformer, util

from config import SENTENCE_TRANSFORMER_MODEL
from src.phase2_skill_matching.skill_extractor import extract_skills


@lru_cache(maxsize=1)
def _load_embedder() -> SentenceTransformer:
    return SentenceTransformer(SENTENCE_TRANSFORMER_MODEL)


@dataclass
class MatchResult:
    skill_overlap_score: float          # 0-1, exact taxonomy skill overlap
    semantic_similarity_score: float    # 0-1, embedding cosine similarity
    overall_match_score: float          # 0-1, weighted blend
    matched_skills: List[str] = field(default_factory=list)
    missing_skills: List[str] = field(default_factory=list)
    extra_skills: List[str] = field(default_factory=list)  # candidate has, JD doesn't ask for


def _skill_overlap(resume_skills: Set[str], jd_skills: Set[str]) -> float:
    if not jd_skills:
        return 1.0
    return len(resume_skills & jd_skills) / len(jd_skills)


def _semantic_similarity(resume_text: str, jd_text: str) -> float:
    model = _load_embedder()
    embeddings = model.encode([resume_text, jd_text], convert_to_tensor=True)
    score = util.cos_sim(embeddings[0], embeddings[1]).item()
    # cos_sim can be slightly negative for unrelated text; clamp to [0, 1]
    return max(0.0, min(1.0, (score + 1) / 2 if score < 0 else score))


def match_resume_to_jd(
    resume_text: str,
    jd_text: str,
    skill_weight: float = 0.6,
    semantic_weight: float = 0.4,
) -> MatchResult:
    resume_skills = extract_skills(resume_text)
    jd_skills = extract_skills(jd_text)

    overlap_score = _skill_overlap(resume_skills, jd_skills)
    semantic_score = _semantic_similarity(resume_text, jd_text)
    overall = skill_weight * overlap_score + semantic_weight * semantic_score

    return MatchResult(
        skill_overlap_score=round(overlap_score, 3),
        semantic_similarity_score=round(semantic_score, 3),
        overall_match_score=round(overall, 3),
        matched_skills=sorted(resume_skills & jd_skills),
        missing_skills=sorted(jd_skills - resume_skills),
        extra_skills=sorted(resume_skills - jd_skills),
    )


if __name__ == "__main__":
    resume = "Backend developer with Python, Flask, REST APIs, and Docker experience."
    jd = "Looking for a Python engineer with Flask, Docker, AWS, and MongoDB experience."

    result = match_resume_to_jd(resume, jd)
    print(result)
