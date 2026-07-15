"""
Phase 1 — Resume Parser
------------------------
Extracts raw text from resumes in PDF, DOCX, or TXT format, and does a
first-pass split into logical sections (Education, Experience, Skills, etc.)
using heading heuristics. This gives every downstream module clean,
structured input instead of one giant blob of text.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Dict, List

import pdfplumber
import docx


# Common resume section headers. Extend this list as you see more real resumes.
SECTION_HEADERS = [
    "summary", "objective", "experience", "work experience", "professional experience",
    "education", "skills", "technical skills", "projects", "certifications",
    "achievements", "publications", "extracurricular", "languages",
]

_HEADER_PATTERN = re.compile(
    r"^\s*(" + "|".join(re.escape(h) for h in SECTION_HEADERS) + r")\s*:?\s*$",
    re.IGNORECASE,
)


class ResumeParseError(Exception):
    """Raised when a resume file can't be read or parsed."""


def extract_text(file_path: str | Path) -> str:
    """Extract raw text from a .pdf, .docx, or .txt file."""
    file_path = Path(file_path)
    suffix = file_path.suffix.lower()

    if not file_path.exists():
        raise ResumeParseError(f"File not found: {file_path}")

    try:
        if suffix == ".pdf":
            return _extract_from_pdf(file_path)
        elif suffix == ".docx":
            return _extract_from_docx(file_path)
        elif suffix == ".txt":
            return file_path.read_text(encoding="utf-8", errors="ignore")
        else:
            raise ResumeParseError(f"Unsupported file type: {suffix}")
    except ResumeParseError:
        raise
    except Exception as exc:  # noqa: BLE001
        raise ResumeParseError(f"Failed to parse {file_path.name}: {exc}") from exc


def _extract_from_pdf(file_path: Path) -> str:
    text_chunks: List[str] = []
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text() or ""
            text_chunks.append(page_text)
    return "\n".join(text_chunks)


def _extract_from_docx(file_path: Path) -> str:
    document = docx.Document(str(file_path))
    return "\n".join(p.text for p in document.paragraphs)


def split_into_sections(raw_text: str) -> Dict[str, str]:
    """
    Split resume text into a dict of {section_name: section_text}.
    Anything before the first recognized header is stored under 'header'
    (this is usually the name / contact info block).
    """
    lines = raw_text.splitlines()
    sections: Dict[str, List[str]] = {"header": []}
    current_section = "header"

    for line in lines:
        match = _HEADER_PATTERN.match(line.strip())
        if match:
            current_section = match.group(1).lower()
            sections.setdefault(current_section, [])
        else:
            sections[current_section].append(line)

    return {name: "\n".join(content).strip() for name, content in sections.items()}


def parse_resume(file_path: str | Path) -> Dict[str, str]:
    """Convenience wrapper: extract text + split into sections in one call."""
    raw_text = extract_text(file_path)
    sections = split_into_sections(raw_text)
    sections["_raw_text"] = raw_text
    return sections


if __name__ == "__main__":
    import sys

    if len(sys.argv) != 2:
        print("Usage: python parser.py <path_to_resume>")
        sys.exit(1)

    result = parse_resume(sys.argv[1])
    for section, content in result.items():
        print(f"\n=== {section.upper()} ===")
        print(content[:400])
