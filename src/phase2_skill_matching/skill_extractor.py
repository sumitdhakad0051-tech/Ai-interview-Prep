"""
Phase 2 — Skill Extraction
----------------------------
Extracts a normalized set of skills from free text (resume or JD) using
a curated skills taxonomy + spaCy's PhraseMatcher for fast, reliable
multi-word phrase matching (e.g. "machine learning", "sentence transformers").

This is intentionally taxonomy-driven rather than pure NER, because resume
skill vocab is fairly closed-set and precision matters more than recall here.
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Dict, List, Set

import spacy
from spacy.matcher import PhraseMatcher

from config import SKILLS_TAXONOMY_PATH, SPACY_MODEL


@lru_cache(maxsize=1)
def _load_taxonomy() -> Dict[str, List[str]]:
    with open(SKILLS_TAXONOMY_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


@lru_cache(maxsize=1)
def _load_matcher():
    nlp = spacy.load(SPACY_MODEL)
    matcher = PhraseMatcher(nlp.vocab, attr="LOWER")

    taxonomy = _load_taxonomy()
    all_skills = [skill for skills in taxonomy.values() for skill in skills]
    patterns = [nlp.make_doc(skill) for skill in all_skills]
    matcher.add("SKILLS", patterns)

    return nlp, matcher


def extract_skills(text: str) -> Set[str]:
    """Return the set of taxonomy skills found in the given text."""
    nlp, matcher = _load_matcher()
    doc = nlp(text.lower())
    matches = matcher(doc)

    found = {doc[start:end].text.strip() for _, start, end in matches}
    return found


def categorize_skills(skills: Set[str]) -> Dict[str, List[str]]:
    """Group extracted skills back into their taxonomy categories."""
    taxonomy = _load_taxonomy()
    categorized: Dict[str, List[str]] = {cat: [] for cat in taxonomy}

    for skill in skills:
        for category, cat_skills in taxonomy.items():
            if skill in cat_skills:
                categorized[category].append(skill)
                break

    return {cat: sorted(sk) for cat, sk in categorized.items() if sk}


if __name__ == "__main__":
    sample_resume = """
    Experienced backend developer skilled in Python, Flask, and REST API design.
    Built ML pipelines using scikit-learn and Pandas. Familiar with Docker and AWS.
    """
    skills = extract_skills(sample_resume)
    print("Extracted skills:", skills)
    print("Categorized:", categorize_skills(skills))
