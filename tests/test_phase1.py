"""Unit tests for Phase 1 — resume parsing & section splitting."""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from src.phase1_resume_parser.parser import split_into_sections

SAMPLE_RESUME_TEXT = """John Doe
john@example.com | (555) 123-4567

Summary
Backend engineer with 4 years of experience building scalable APIs.

Experience
Software Engineer, Acme Corp (2021-Present)
Built REST APIs using Flask and PostgreSQL.

Education
B.Tech in Computer Science, XYZ University (2021)

Skills
Python, Flask, Docker, AWS, SQL
"""


def test_split_into_sections_finds_all_headers():
    sections = split_into_sections(SAMPLE_RESUME_TEXT)

    assert "summary" in sections
    assert "experience" in sections
    assert "education" in sections
    assert "skills" in sections


def test_header_section_captures_contact_info():
    sections = split_into_sections(SAMPLE_RESUME_TEXT)
    assert "John Doe" in sections["header"]
    assert "john@example.com" in sections["header"]


def test_skills_section_content():
    sections = split_into_sections(SAMPLE_RESUME_TEXT)
    assert "Python" in sections["skills"]
    assert "Docker" in sections["skills"]
