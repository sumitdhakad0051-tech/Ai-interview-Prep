"""Unit tests for Phase 5 — readiness scoring (pure logic, no ML deps)."""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from src.phase5_readiness_score.scorer import compute_readiness, readiness_label


def test_readiness_score_is_within_bounds():
    report = compute_readiness(
        skill_overlap_score=0.8,
        answer_scores=[90, 85, 70],
        matched_skills=["python", "flask", "docker", "sql"],
        missing_skills=["aws"],
    )
    assert 0 <= report.readiness_score <= 100


def test_readiness_label_thresholds():
    assert readiness_label(90) == "Interview Ready"
    assert readiness_label(65) == "Almost There"
    assert readiness_label(45) == "Needs Preparation"
    assert readiness_label(10) == "Significant Gaps — Keep Practicing"


def test_recommendations_prioritize_missing_skills():
    report = compute_readiness(
        skill_overlap_score=0.5,
        answer_scores=[60],
        matched_skills=["python"],
        missing_skills=["aws", "mongodb", "docker"],
    )
    assert any("aws" in rec for rec in report.recommendations)
