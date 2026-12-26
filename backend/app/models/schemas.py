"""Pydantic request and response schemas for TalentLens AI."""

from __future__ import annotations

from typing import Any, Optional

from pydantic import BaseModel, Field, field_validator


class AnalyzeTextRequest(BaseModel):
    """Payload for analyzing pasted resume text."""

    resume_text: str = Field(..., min_length=40, max_length=50000, description="Full plain text of the resume")
    job_description: Optional[str] = Field(
        default="", max_length=25000, description="Optional target job description text"
    )
    target_role: Optional[str] = Field(
        default=None, max_length=120, description="Optional preferred career role from /api/v1/roles"
    )
    candidate_label: Optional[str] = Field(
        default=None, max_length=120, description="Optional friendly label for saved history"
    )

    @field_validator("resume_text")
    @classmethod
    def strip_and_check(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 40:
            raise ValueError("Resume text must contain at least 40 meaningful characters.")
        return cleaned

    @field_validator("job_description")
    @classmethod
    def clean_jd(cls, value: Optional[str]) -> str:
        return (value or "").strip()


class RoleMatch(BaseModel):
    """Role probability + TF-IDF similarity entry."""

    role: str
    category: str
    classifier_probability: float
    profile_similarity: float
    combined_match: float
    description: str


class SkillCategoryBreakdown(BaseModel):
    category: str
    skills: list[str]


class SectionAudit(BaseModel):
    contact_email: bool
    contact_phone: bool
    linkedin_or_github: bool
    summary: bool
    skills: bool
    experience: bool
    projects: bool
    education: bool
    certifications: bool
    found_sections: list[str]
    missing_recommended: list[str]


class ScoreComponent(BaseModel):
    key: str
    label: str
    score: float
    weight_percent: int
    weighted_contribution: float
    detail: str


class RecommendationItem(BaseModel):
    priority: str  # "high" | "medium" | "low"
    category: str
    title: str
    detail: str
    action: str


class AnalysisSignals(BaseModel):
    word_count: int
    bullet_count: int
    quantified_metrics_count: int
    quantified_examples: list[str]
    action_verbs_found: list[str]
    weak_phrases_found: list[str]
    readability_band: str


class AnalysisResponse(BaseModel):
    """Complete structured response returned by /analyze and /analyze-file."""

    analysis_id: int
    created_at: str
    candidate_label: str
    source_type: str
    filename: Optional[str] = None

    # Headline scores (0–100)
    ats_score: float
    ats_grade: str
    role_match_score: float
    jd_similarity_score: Optional[float] = None
    skill_coverage_score: float

    # Role predictions
    predicted_role: str
    prediction_confidence: float
    effective_target_role: str
    role_matches: list[RoleMatch]

    # Skill intelligence
    extracted_skills: list[str]
    skills_by_category: list[SkillCategoryBreakdown]
    matched_core_skills: list[str]
    missing_core_skills: list[str]
    matched_preferred_skills: list[str]
    missing_preferred_skills: list[str]
    jd_matched_skills: list[str]
    jd_missing_skills: list[str]
    jd_top_keywords_missing: list[str]

    # Document quality & transparency
    score_breakdown: list[ScoreComponent]
    section_audit: SectionAudit
    signals: AnalysisSignals
    recommendations: list[RecommendationItem]
    ai_explanation: str
    processing_ms: float


class HistorySummary(BaseModel):
    id: int
    candidate_label: str
    source_type: str
    filename: Optional[str] = None
    target_role: str
    predicted_role: str
    prediction_confidence: float
    ats_score: float
    jd_similarity: Optional[float] = None
    skill_coverage: float
    word_count: int
    created_at: str


class HistoryDetail(HistorySummary):
    result: dict[str, Any]


class HealthResponse(BaseModel):
    status: str
    app_name: str
    version: str
    model_loaded: bool
    database_ready: bool
    roles_indexed: int
    skills_indexed: int


class StatsResponse(BaseModel):
    total_analyses: int
    avg_ats_score: float
    highest_ats_score: float
    avg_skill_coverage: float
    top_predicted_role: Optional[str] = None
    roles_indexed: int
    skills_indexed: int
    model_accuracy: Optional[float] = None
    model_f1_weighted: Optional[float] = None
    training_samples: Optional[int] = None
