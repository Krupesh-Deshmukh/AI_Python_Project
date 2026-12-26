"""Explainable ATS readiness scorer and actionable recommendation engine.

Zero hardcoded or random scores: every point comes from a documented mathematical
component weighted according to `settings.py`.
"""

from __future__ import annotations

from typing import Any

from app.config.settings import settings


def compute_score_and_recommendations(
    *,
    effective_target_role: str,
    role_match_score: float,
    jd_similarity_score: float | None,
    role_skill_coverage: float,
    jd_skill_coverage: float | None,
    missing_core_skills: list[str],
    missing_preferred_skills: list[str],
    jd_missing_skills: list[str],
    jd_top_keywords_missing: list[str],
    section_audit: dict[str, Any],
    signals: dict[str, Any],
) -> tuple[float, float, list[dict[str, Any]], list[dict[str, Any]], str]:
    """Compute final ATS score, effective skill coverage, component breakdown, recommendations, and explanation."""

    # 1. Semantic Similarity component (30% weight)
    # When a JD is provided, blend exact JD cosine similarity (scaled realistically) with role fit.
    if jd_similarity_score is not None:
        # Raw TF-IDF cosine between resume and JD of 0.45+ is already strong textual overlap
        scaled_jd = min(100.0, jd_similarity_score * 1.75)
        sim_component_score = round(0.65 * scaled_jd + 0.35 * role_match_score, 1)
        sim_detail = (
            f"Combines Resume↔JD TF-IDF cosine similarity ({jd_similarity_score:.1f}% raw, "
            f"scaled {scaled_jd:.1f}/100) with {effective_target_role} profile fit ({role_match_score:.1f})."
        )
    else:
        sim_component_score = round(min(100.0, role_match_score * 1.15), 1)
        sim_detail = (
            f"Measures alignment between your resume vectors and the {effective_target_role} profile "
            f"(no custom JD provided)."
        )

    # 2. Skill Coverage component (30% weight)
    if jd_skill_coverage is not None:
        effective_skill_coverage = round(0.60 * jd_skill_coverage + 0.40 * role_skill_coverage, 1)
        skill_detail = (
            f"Blends Job Description skill match ({jd_skill_coverage:.1f}%) with "
            f"{effective_target_role} core/preferred coverage ({role_skill_coverage:.1f}%)."
        )
    else:
        effective_skill_coverage = round(role_skill_coverage, 1)
        skill_detail = (
            f"Weighted match across {effective_target_role} core skills (75%) and preferred skills (25%)."
        )

    # 3. Section & Contact Completeness component (15% weight)
    sec_points = 0.0
    if section_audit["contact_email"]:
        sec_points += 15.0
    if section_audit["contact_phone"]:
        sec_points += 10.0
    if section_audit["linkedin_or_github"]:
        sec_points += 10.0
    if section_audit["summary"]:
        sec_points += 10.0
    if section_audit["skills"]:
        sec_points += 15.0
    if section_audit["experience"] or section_audit["projects"]:
        sec_points += 20.0
    if section_audit["education"]:
        sec_points += 15.0
    if section_audit["certifications"]:
        sec_points += 5.0
    sec_score = round(min(100.0, sec_points), 1)
    sec_detail = (
        f"Detected {len(section_audit['found_sections'])}/6 standard sections plus "
        f"{'complete' if section_audit['contact_email'] and section_audit['contact_phone'] else 'partial'} contact info."
    )

    # 4. Quantified Impact Signals (15% weight)
    # 5+ quantified achievements (%, $, ms, users, F1, etc.) reaches 100.
    m_count = int(signals["quantified_metrics_count"])
    impact_score = round(min(100.0, (m_count / 5.0) * 100.0), 1)
    impact_detail = (
        f"Found {m_count} measurable outcome signal(s) "
        f"({', '.join(signals['quantified_examples'][:3]) if signals['quantified_examples'] else 'none detected'})."
    )

    # 5. Readability, Structure & Action Verbs (10% weight)
    wc = int(signals["word_count"])
    if 280 <= wc <= 900:
        length_pts = 45.0
    elif 180 <= wc < 280 or 900 < wc <= 1200:
        length_pts = 30.0
    else:
        length_pts = 15.0

    verb_pts = min(35.0, len(signals["action_verbs_found"]) * 5.0)
    bullet_pts = 20.0 if signals["bullet_count"] >= 4 else (10.0 if signals["bullet_count"] >= 1 else 0.0)
    weak_penalty = min(20.0, len(signals["weak_phrases_found"]) * 7.0)
    readability_score = round(max(0.0, min(100.0, length_pts + verb_pts + bullet_pts - weak_penalty)), 1)
    readability_detail = (
        f"{wc} words, {signals['bullet_count']} bullets, {len(signals['action_verbs_found'])} action verb(s), "
        f"{len(signals['weak_phrases_found'])} weak phrase(s)."
    )

    breakdown = [
        {
            "key": "similarity",
            "label": "Semantic Alignment (TF-IDF)",
            "score": sim_component_score,
            "weight_percent": int(settings.weight_similarity * 100),
            "weighted_contribution": round(sim_component_score * settings.weight_similarity, 1),
            "detail": sim_detail,
        },
        {
            "key": "skills",
            "label": "Skill Coverage",
            "score": effective_skill_coverage,
            "weight_percent": int(settings.weight_skill_coverage * 100),
            "weighted_contribution": round(effective_skill_coverage * settings.weight_skill_coverage, 1),
            "detail": skill_detail,
        },
        {
            "key": "sections",
            "label": "ATS Structure & Contact",
            "score": sec_score,
            "weight_percent": int(settings.weight_sections * 100),
            "weighted_contribution": round(sec_score * settings.weight_sections, 1),
            "detail": sec_detail,
        },
        {
            "key": "impact",
            "label": "Quantified Impact",
            "score": impact_score,
            "weight_percent": int(settings.weight_quantified_impact * 100),
            "weighted_contribution": round(impact_score * settings.weight_quantified_impact, 1),
            "detail": impact_detail,
        },
        {
            "key": "readability",
            "label": "Action Verbs & Readability",
            "score": readability_score,
            "weight_percent": int(settings.weight_readability_verbs * 100),
            "weighted_contribution": round(readability_score * settings.weight_readability_verbs, 1),
            "detail": readability_detail,
        },
    ]

    final_ats = round(sum(item["weighted_contribution"] for item in breakdown), 1)
    final_ats = max(0.0, min(100.0, final_ats))

    # Build prioritized, evidence-based recommendations
    recommendations: list[dict[str, Any]] = []

    if jd_missing_skills:
        top_missing = ", ".join(jd_missing_skills[:6])
        recommendations.append(
            {
                "priority": "high",
                "category": "Job Description Gap",
                "title": "Add Missing Job-Specific Skills",
                "detail": f"Your resume does not mention {len(jd_missing_skills)} skill(s) listed in the target JD: {top_missing}.",
                "action": "Incorporate genuinely practiced skills into your Technical Skills section and project bullets using exact phrasing.",
            }
        )

    if missing_core_skills:
        recommendations.append(
            {
                "priority": "high",
                "category": "Core Role Skills",
                "title": f"Close Core Skill Gaps for {effective_target_role}",
                "detail": f"Key core competencies missing from your profile: {', '.join(missing_core_skills[:5])}.",
                "action": "Build a small portfolio project or coursework module demonstrating at least 2 of these core skills.",
            }
        )

    if m_count < 3:
        recommendations.append(
            {
                "priority": "high",
                "category": "Impact Metrics",
                "title": "Quantify Your Achievements with Numbers",
                "detail": f"Only {m_count} measurable result(s) were detected. Recruiters and ATS reviewers favor evidence of impact.",
                "action": "Rewrite bullets using Action + Tool + Metric (e.g., 'Reduced API response time by 35% using Redis caching').",
            }
        )

    if section_audit["missing_recommended"]:
        missing_secs = ", ".join(section_audit["missing_recommended"][:4])
        recommendations.append(
            {
                "priority": "medium",
                "category": "ATS Formatting",
                "title": "Include Missing Standard Sections",
                "detail": f"Missing or unrecognized sections: {missing_secs}.",
                "action": "Use clear single-line headings such as 'Technical Skills', 'Experience', 'Projects', and 'Education'.",
            }
        )

    if signals["weak_phrases_found"]:
        recommendations.append(
            {
                "priority": "medium",
                "category": "Writing Clarity",
                "title": "Replace Passive or Generic Phrases",
                "detail": f"Detected weak phrasing: {', '.join(signals['weak_phrases_found'][:4])}.",
                "action": "Start each bullet with strong verbs like 'Engineered', 'Automated', 'Optimized', or 'Validated'.",
            }
        )

    if wc < 220:
        recommendations.append(
            {
                "priority": "medium",
                "category": "Content Depth",
                "title": "Expand Technical & Project Context",
                "detail": f"At {wc} words, the resume is relatively brief for automated matching.",
                "action": "Aim for 350–650 words detailing tools used, architecture choices, and verified outcomes.",
            }
        )

    if missing_preferred_skills and len(recommendations) < 6:
        recommendations.append(
            {
                "priority": "low",
                "category": "Growth Roadmap",
                "title": "Stand Out With Preferred Bonus Skills",
                "detail": f"Adding preferred skills like {', '.join(missing_preferred_skills[:4])} can elevate your ranking.",
                "action": "Target one bonus skill per month alongside hands-on documentation on GitHub.",
            }
        )

    if jd_top_keywords_missing and len(recommendations) < 6:
        recommendations.append(
            {
                "priority": "low",
                "category": "Keyword Optimization",
                "title": "Align Vocabulary With JD Terms",
                "detail": f"Additional JD terms absent from resume: {', '.join(jd_top_keywords_missing[:6])}.",
                "action": "Mirror relevant domain nouns naturally in your Summary and project descriptions.",
            }
        )

    if not recommendations:
        recommendations.append(
            {
                "priority": "low",
                "category": "Polish",
                "title": "Maintain Strong Tailoring",
                "detail": "Your resume demonstrates solid structure, skill coverage, and measurable impact.",
                "action": "Run a quick tailored scan before each application to keep keywords aligned with specific JDs.",
            }
        )

    # Generate transparent, human-readable AI summary explanation
    explanation_parts = [
        f"Our TF-IDF + Logistic Regression pipeline evaluated your resume against {effective_target_role}, "
        f"yielding an overall ATS Readiness Score of {final_ats:.1f}/100.",
        f"Semantic alignment scored {sim_component_score:.1f}/100 and skill coverage scored {effective_skill_coverage:.1f}/100.",
    ]
    if jd_similarity_score is not None:
        explanation_parts.append(
            f"Direct cosine similarity against the supplied Job Description is {jd_similarity_score:.1f}%."
        )
    if missing_core_skills:
        explanation_parts.append(
            f"The biggest lift comes from addressing missing core skill(s): {', '.join(missing_core_skills[:3])}."
        )
    if m_count >= 3:
        explanation_parts.append(f"Strong point: {m_count} quantified outcomes strengthen credibility.")
    else:
        explanation_parts.append("Key opportunity: adding 3–5 numeric impact metrics will significantly boost readiness.")

    return final_ats, effective_skill_coverage, breakdown, recommendations, " ".join(explanation_parts)
