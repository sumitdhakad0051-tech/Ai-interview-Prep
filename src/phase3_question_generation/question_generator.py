"""
Phase 3 — Interview Question Generation
------------------------------------------
Generates targeted interview questions from two sources:

1. Rule-based templates keyed off missing/required skills (fast, reliable,
   no GPU needed — good default and fallback).
2. An optional Hugging Face text2text model (e.g. flan-t5-base) for more
   natural, varied phrasing when available.

Design note: rule-based generation is the default because it's deterministic,
free, and doesn't require a downloaded model. The LLM path is opt-in via
`use_model=True` so Phase 3 works out of the box in the free tier of this
project before you plug in a bigger model.
"""

from __future__ import annotations

from functools import lru_cache
from typing import List

TEMPLATES = {
    "skill": [
        "Can you describe a project where you used {skill}?",
        "What challenges have you faced while working with {skill}, and how did you solve them?",
        "How would you explain {skill} to a junior developer who has never used it?",
        "Walk me through how {skill} fits into a system you've built.",
    ],
    "behavioral": [
        "Tell me about a time you had to learn a new technology quickly for a project.",
        "Describe a situation where you disagreed with a teammate's technical decision. What did you do?",
        "Tell me about a project that didn't go as planned. What did you learn?",
    ],
    "gap": [
        "The role requires {skill}, which isn't listed on your resume — do you have any exposure to it?",
        "How would you go about ramping up on {skill} if you were hired for this role?",
    ],
}


@lru_cache(maxsize=1)
def _load_generator_model():
    """Lazily load a Hugging Face text2text-generation pipeline (optional)."""
    from transformers import pipeline
    from config import QUESTION_GEN_MODEL

    return pipeline("text2text-generation", model=QUESTION_GEN_MODEL)


def generate_skill_questions(skills: List[str], per_skill: int = 1) -> List[str]:
    """Rule-based questions for skills the candidate DOES have (depth check)."""
    questions = []
    for i, skill in enumerate(skills):
        template = TEMPLATES["skill"][i % len(TEMPLATES["skill"])]
        questions.append(template.format(skill=skill))
        if per_skill > 1:
            second = TEMPLATES["skill"][(i + 1) % len(TEMPLATES["skill"])]
            questions.append(second.format(skill=skill))
    return questions


def generate_gap_questions(missing_skills: List[str]) -> List[str]:
    """Questions that probe skills required by the JD but missing from the resume."""
    questions = []
    for i, skill in enumerate(missing_skills):
        template = TEMPLATES["gap"][i % len(TEMPLATES["gap"])]
        questions.append(template.format(skill=skill))
    return questions


def generate_behavioral_questions(n: int = 3) -> List[str]:
    return TEMPLATES["behavioral"][:n]


def generate_llm_question(skill: str) -> str:
    """
    Optional: use a Hugging Face seq2seq model for a more natural question.
    Falls back to the rule-based template if the model isn't available.
    """
    try:
        generator = _load_generator_model()
        prompt = f"Write one interview question to test a candidate's knowledge of {skill}."
        output = generator(prompt, max_new_tokens=40)[0]["generated_text"]
        return output.strip()
    except Exception:
        return TEMPLATES["skill"][0].format(skill=skill)


def generate_question_set(matched_skills: List[str], missing_skills: List[str]) -> dict:
    """Full question set for one mock-interview session."""
    return {
        "skill_questions": generate_skill_questions(matched_skills[:5]),
        "gap_questions": generate_gap_questions(missing_skills[:3]),
        "behavioral_questions": generate_behavioral_questions(3),
    }


if __name__ == "__main__":
    qs = generate_question_set(
        matched_skills=["python", "flask", "docker"],
        missing_skills=["aws", "mongodb"],
    )
    for category, questions in qs.items():
        print(f"\n{category}:")
        for q in questions:
            print(" -", q)
