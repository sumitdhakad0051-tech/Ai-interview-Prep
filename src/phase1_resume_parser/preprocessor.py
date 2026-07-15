"""
Phase 1 — NLP Preprocessing
-----------------------------
Cleans and normalizes text extracted from resumes / job descriptions so
that later phases (skill extraction, matching, embeddings) work with
consistent input.

Uses spaCy for tokenization/lemmatization and NLTK for stopword lists.
Both libraries are loaded lazily so importing this module is cheap even
if the models aren't downloaded yet (helpful for unit tests).
"""

from __future__ import annotations

import re
from functools import lru_cache
from typing import List

import nltk
import spacy

from config import SPACY_MODEL


def _ensure_nltk_data() -> None:
    for pkg in ("punkt", "punkt_tab", "stopwords"):
        try:
            nltk.data.find(f"tokenizers/{pkg}" if "punkt" in pkg else f"corpora/{pkg}")
        except LookupError:
            nltk.download(pkg, quiet=True)


@lru_cache(maxsize=1)
def _load_spacy():
    try:
        return spacy.load(SPACY_MODEL)
    except OSError as exc:
        raise RuntimeError(
            f"spaCy model '{SPACY_MODEL}' not found. Run:\n"
            f"    python -m spacy download {SPACY_MODEL}"
        ) from exc


@lru_cache(maxsize=1)
def _stopwords() -> set:
    _ensure_nltk_data()
    from nltk.corpus import stopwords

    return set(stopwords.words("english"))


def clean_text(text: str) -> str:
    """Basic normalization: collapse whitespace, strip bullets/odd unicode."""
    text = text.replace("\u2022", " ").replace("\u2013", "-")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{2,}", "\n", text)
    return text.strip()


def tokenize_and_lemmatize(text: str, remove_stopwords: bool = True) -> List[str]:
    """Return a list of lemmatized, lowercased tokens (alpha tokens only)."""
    nlp = _load_spacy()
    doc = nlp(clean_text(text))
    stop = _stopwords() if remove_stopwords else set()

    tokens = [
        tok.lemma_.lower()
        for tok in doc
        if tok.is_alpha and tok.lemma_.lower() not in stop and not tok.is_space
    ]
    return tokens


def sentence_split(text: str) -> List[str]:
    """Split text into sentences (used by question generation & evaluation)."""
    nlp = _load_spacy()
    doc = nlp(clean_text(text))
    return [sent.text.strip() for sent in doc.sents if sent.text.strip()]


def extract_noun_chunks(text: str) -> List[str]:
    """Useful for pulling out candidate skill/tech phrases (e.g. 'machine learning')."""
    nlp = _load_spacy()
    doc = nlp(clean_text(text))
    return list({chunk.text.lower().strip() for chunk in doc.noun_chunks})


if __name__ == "__main__":
    sample = "Experienced Software Engineer skilled in Python, Flask, and Machine Learning."
    print("Cleaned:", clean_text(sample))
    print("Tokens:", tokenize_and_lemmatize(sample))
    print("Noun chunks:", extract_noun_chunks(sample))
