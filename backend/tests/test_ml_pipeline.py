"""Unit tests for NLP preprocessing, skill extraction, ML inference, and ATS scoring."""

from __future__ import annotations

import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

from app.services.ml_service import ml_service  # noqa: E402
from app.services.nlp_service import clean_for_ml, detect_sections, extract_writing_signals  # noqa: E402
from app.services.skill_service import skill_extractor  # noqa: E402


def test_clean_for_ml_preserves_tech_tokens() -> None:
    raw = "Experienced with C++, C#, Node.js, CI/CD, and scikit-learn pipelines."
    cleaned = clean_for_ml(raw)
    assert "c++" in cleaned
    assert "c#" in cleaned
    assert "node.js" in cleaned
    assert "ci/cd" in cleaned
    assert "scikit-learn" in cleaned


def test_skill_extraction_and_aliases_no_false_positives() -> None:
    text = "Built React apps using js, ts, postgres, k8s, ml, and sklearn."
    skills = skill_extractor.extract(text)
    assert "React" in skills
    assert "JavaScript" in skills
    assert "TypeScript" in skills
    assert "PostgreSQL" in skills
    assert "Kubernetes" in skills
    assert "Machine Learning" in skills
    assert "scikit-learn" in skills
    # Ensure short tokens 'R' or 'C' or 'Go' are NOT falsely matched
    assert "R" not in skills
    assert "C" not in skills
    assert "Go" not in skills


def test_section_and_signal_detection() -> None:
    sample = """
    Priya Sharma
    priya@example.com | +91 9876543210 | github.com/priya

    Summary
    ML engineer focused on NLP systems.

    Technical Skills
    Python, scikit-learn, FastAPI

    Experience
    - Built classification API improving F1-score by 18% across 10,000 tickets.
    - Reduced latency by 40% with NumPy vectorization.

    Education
    B.Tech CS
    """
    audit = detect_sections(sample)
    assert audit["contact_email"] is True
    assert audit["contact_phone"] is True
    assert audit["linkedin_or_github"] is True
    assert audit["summary"] is True
    assert audit["skills"] is True
    assert audit["experience"] is True
    assert audit["education"] is True

    signals = extract_writing_signals(sample)
    assert signals["quantified_metrics_count"] >= 2
    assert signals["bullet_count"] >= 2
    assert "built" in signals["action_verbs_found"]


def test_ml_probabilities_sum_to_100_and_similarity_bounds() -> None:
    resume = (
        "Machine Learning Engineer experienced in Python, PyTorch, TensorFlow, "
        "scikit-learn, Hugging Face NLP, FastAPI deployment, Docker, and MLOps."
    )
    matches = ml_service.predict_roles(resume)
    assert len(matches) == 10
    prob_sum = sum(m["classifier_probability"] for m in matches)
    assert 98.0 <= prob_sum <= 102.0
    assert matches[0]["role"] == "Machine Learning Engineer"

    jd = "Hiring Machine Learning Engineer with Python, PyTorch, Docker, and FastAPI."
    sim, missing = ml_service.compute_jd_similarity(resume, jd)
    assert 0.0 <= sim <= 100.0
    assert sim > 20.0
    assert isinstance(missing, list)
