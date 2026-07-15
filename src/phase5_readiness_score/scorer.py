"""
Phase 5 — Readiness Score & Recommendations
-----------------------------------------------
Aggregates Phase 2 (resume-JD match) and Phase 4 (answer evaluations) into
a single 0-100 "interview readiness" score, plus a prioritized list of
learning recommendations (weakest skills first).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List

from config import READINESS_WEIGHTS


@dataclass
class ReadinessReport:
    readiness_score: float
    skill_match_pct: float
    avg_answer_score: float
    coverage_pct: float
    strengths: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)


def compute_readiness(
    skill_overlap_score: float,      # 0-1, from Phase 2 MatchResult
    answer_scores: List[float],      # list of 0-100 scores from Phase 4
    matched_skills: List[str],
    missing_skills: List[str],
) -> ReadinessReport:
    avg_answer = sum(answer_scores) / len(answer_scores) if answer_scores else 0.0
    coverage = len(matched_skills) / (len(matched_skills) + len(missing_skills)) if (matched_skills or missing_skills) else 1.0

    weights = READINESS_WEIGHTS
    readiness = (
        weights["skill_match"] * (skill_overlap_score * 100)
        + weights["answer_quality"] * avg_answer
        + weights["coverage"] * (coverage * 100)
    )

    recommendations = [f"Study and practice: {skill}" for skill in missing_skills[:5]]
    if avg_answer < 65:
        recommendations.append("Practice more mock answers — focus on covering key technical terms explicitly.")

    strengths = matched_skills[:5]

    return ReadinessReport(
        readiness_score=round(readiness, 1),
        skill_match_pct=round(skill_overlap_score * 100, 1),
        avg_answer_score=round(avg_answer, 1),
        coverage_pct=round(coverage * 100, 1),
        strengths=strengths,
        recommendations=recommendations,
    )


def readiness_label(score: float) -> str:
    if score >= 80:
        return "Interview Ready"
    if score >= 60:
        return "Almost There"
    if score >= 40:
        return "Needs Preparation"
    return "Significant Gaps — Keep Practicing"


if __name__ == "__main__":
    report = compute_readiness(
        skill_overlap_score=0.75,
        answer_scores=[80, 65, 90],
        matched_skills=["python", "flask", "docker"],
        missing_skills=["aws", "mongodb"],
    )
    print(report)
    print(readiness_label(report.readiness_score))
