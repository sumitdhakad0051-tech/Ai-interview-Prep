"""
Phase 6 — Flask Application
------------------------------
Wires all five backend phases into a small set of HTTP endpoints:

  POST /api/upload-resume     -> parse resume, return extracted text/sections
  POST /api/match             -> resume-JD skill match + gap analysis
  POST /api/questions         -> generate interview questions from a match
  POST /api/evaluate-answer   -> score one candidate answer
  POST /api/readiness         -> aggregate final readiness report
  GET  /                      -> simple demo UI

Run with:  python app/main.py   (add project root to PYTHONPATH first, see README)
"""

from __future__ import annotations

import sys
from pathlib import Path

# Allow `python app/main.py` to import from project root (src/, config.py)
sys.path.append(str(Path(__file__).resolve().parent.parent))

from flask import Flask, jsonify, render_template, request
from werkzeug.utils import secure_filename

from config import ALLOWED_RESUME_EXTENSIONS, UPLOAD_DIR
from src.database.db import init_db
from src.phase1_resume_parser.parser import parse_resume
from src.phase2_skill_matching.jd_matcher import match_resume_to_jd
from src.phase3_question_generation.question_generator import generate_question_set
from src.phase4_answer_evaluation.evaluator import evaluate_answer
from src.phase5_readiness_score.scorer import compute_readiness, readiness_label

app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/upload-resume", methods=["POST"])
def upload_resume():
    file = request.files.get("resume")
    if not file or Path(file.filename).suffix.lower() not in ALLOWED_RESUME_EXTENSIONS:
        return jsonify({"error": "Please upload a .pdf, .docx, or .txt resume."}), 400

    filename = secure_filename(file.filename)
    save_path = UPLOAD_DIR / filename
    file.save(save_path)

    sections = parse_resume(save_path)
    return jsonify({"sections": sections})


@app.route("/api/match", methods=["POST"])
def match():
    data = request.get_json(force=True)
    resume_text = data.get("resume_text", "")
    jd_text = data.get("job_description", "")

    if not resume_text or not jd_text:
        return jsonify({"error": "resume_text and job_description are both required."}), 400

    result = match_resume_to_jd(resume_text, jd_text)
    return jsonify(result.__dict__)


@app.route("/api/questions", methods=["POST"])
def questions():
    data = request.get_json(force=True)
    matched = data.get("matched_skills", [])
    missing = data.get("missing_skills", [])

    return jsonify(generate_question_set(matched, missing))


@app.route("/api/evaluate-answer", methods=["POST"])
def evaluate():
    data = request.get_json(force=True)
    candidate_answer = data.get("candidate_answer", "")
    ideal_answer = data.get("ideal_answer", "")

    if not candidate_answer or not ideal_answer:
        return jsonify({"error": "candidate_answer and ideal_answer are both required."}), 400

    result = evaluate_answer(candidate_answer, ideal_answer)
    return jsonify(result.__dict__)


@app.route("/api/readiness", methods=["POST"])
def readiness():
    data = request.get_json(force=True)
    report = compute_readiness(
        skill_overlap_score=data.get("skill_overlap_score", 0.0),
        answer_scores=data.get("answer_scores", []),
        matched_skills=data.get("matched_skills", []),
        missing_skills=data.get("missing_skills", []),
    )
    result = report.__dict__
    result["label"] = readiness_label(report.readiness_score)
    return jsonify(result)


if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5000)
