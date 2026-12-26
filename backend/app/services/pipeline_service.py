"""Orchestrates the end-to-end resume analysis AI pipeline."""

from __future__ import annotations

import time
from datetime import datetime, timezone
from typing import Any

from app.services.db_service import db_service
from app.services.ml_service import ml_service
from app.services.nlp_service import (
    detect_sections,
    extract_writing_signals,
    normalize_whitespace,
)
from app.services.scorer_service import compute_score_and_recommendations
from app.services.skill_service import skill_extractor
from app.utils.helpers import compute_ats_grade, infer_candidate_label


def run_analysis_pipeline(
    *,
    resume_text: str,
    job_description: str = "",
    target_role: str | None = None,
    candidate_label: str | None = None,
    source_type: str = "text",
    filename: str | None = None,
) -> dict[str, Any]:
    """Execute full NLP + ML + ATS pipeline and persist result to SQLite."""
    started = time.perf_counter()

    clean_resume = normalize_whitespace(resume_text)
    clean_jd = normalize_whitespace(job_description or "")

    # 1. Career-track prediction (Logistic Regression probabilities + TF-IDF role cosine similarity)
    role_matches = ml_service.predict_roles(clean_resume)
    top_role = role_matches[0]
    predicted_role = top_role["role"]
    prediction_confidence = top_role["classifier_probability"]

    # Determine which role rubric to benchmark against
    requested_profile = ml_service.get_role_profile(target_role) if target_role else None
    effective_profile = requested_profile or ml_service.get_role_profile(predicted_role)
    assert effective_profile is not None, "At least one role profile must exist."
    effective_target_role = effective_profile["role"]

    # Matching role score for the effective target role
    effective_role_match_entry = next(
        (r for r in role_matches if r["role"] == effective_target_role), top_role
    )
    role_match_score = float(effective_role_match_entry["combined_match"])

    # 2. Skill extraction & taxonomy normalization
    extracted_skills = skill_extractor.extract(clean_resume)
    skills_by_category = skill_extractor.group_by_category(extracted_skills)

    role_skill_gap = skill_extractor.compare_with_role(
        extracted_skills=extracted_skills,
        core_skills=effective_profile["core_skills"],
        preferred_skills=effective_profile["preferred_skills"],
    )

    # 3. Optional Job Description comparison (TF-IDF cosine similarity + JD skill gap)
    jd_similarity_score: float | None = None
    jd_matched_skills: list[str] = []
    jd_missing_skills: list[str] = []
    jd_top_keywords_missing: list[str] = []
    jd_skill_coverage: float | None = None

    if len(clean_jd) >= 20:
        jd_similarity_score, jd_top_keywords_missing = ml_service.compute_jd_similarity(
            clean_resume, clean_jd
        )
        jd_skills = skill_extractor.extract(clean_jd)
        resume_skill_set = set(extracted_skills)
        jd_matched_skills = [s for s in jd_skills if s in resume_skill_set]
        jd_missing_skills = [s for s in jd_skills if s not in resume_skill_set]
        if jd_skills:
            jd_skill_coverage = round((len(jd_matched_skills) / len(jd_skills)) * 100.0, 1)

    # 4. Structure & writing signal detection
    section_audit = detect_sections(clean_resume)
    signals = extract_writing_signals(clean_resume)

    # 5. Weighted explainable ATS scoring & tailored recommendations
    (
        ats_score,
        effective_skill_coverage,
        score_breakdown,
        recommendations,
        ai_explanation,
    ) = compute_score_and_recommendations(
        effective_target_role=effective_target_role,
        role_match_score=role_match_score,
        jd_similarity_score=jd_similarity_score,
        role_skill_coverage=role_skill_gap["role_skill_coverage"],
        jd_skill_coverage=jd_skill_coverage,
        missing_core_skills=role_skill_gap["missing_core"],
        missing_preferred_skills=role_skill_gap["missing_preferred"],
        jd_missing_skills=jd_missing_skills,
        jd_top_keywords_missing=jd_top_keywords_missing,
        section_audit=section_audit,
        signals=signals,
    )

    elapsed_ms = round((time.perf_counter() - started) * 1000.0, 2)
    label = infer_candidate_label(clean_resume, explicit_label=candidate_label, filename=filename)

    payload: dict[str, Any] = {
        "analysis_id": 0,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "candidate_label": label,
        "source_type": source_type,
        "filename": filename,
        "ats_score": ats_score,
        "ats_grade": compute_ats_grade(ats_score),
        "role_match_score": role_match_score,
        "jd_similarity_score": jd_similarity_score,
        "skill_coverage_score": effective_skill_coverage,
        "predicted_role": predicted_role,
        "prediction_confidence": prediction_confidence,
        "effective_target_role": effective_target_role,
        "role_matches": role_matches,
        "extracted_skills": extracted_skills,
        "skills_by_category": skills_by_category,
        "matched_core_skills": role_skill_gap["matched_core"],
        "missing_core_skills": role_skill_gap["missing_core"],
        "matched_preferred_skills": role_skill_gap["matched_preferred"],
        "missing_preferred_skills": role_skill_gap["missing_preferred"],
        "jd_matched_skills": jd_matched_skills,
        "jd_missing_skills": jd_missing_skills,
        "jd_top_keywords_missing": jd_top_keywords_missing,
        "score_breakdown": score_breakdown,
        "section_audit": section_audit,
        "signals": signals,
        "recommendations": recommendations,
        "ai_explanation": ai_explanation,
        "processing_ms": elapsed_ms,
    }

    analysis_id = db_service.save_analysis(payload)
    db_service.update_analysis_id_in_json(analysis_id, payload)
    payload["analysis_id"] = analysis_id
    return payload
