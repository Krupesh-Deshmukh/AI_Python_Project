"""Centralized environment-aware configuration for TalentLens AI."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

# Resolve paths relative to project root
CONFIG_DIR = Path(__file__).resolve().parent
APP_DIR = CONFIG_DIR.parent
BACKEND_DIR = APP_DIR.parent
ROOT_DIR = BACKEND_DIR.parent

load_dotenv(ROOT_DIR / ".env")


def _parse_origins(raw: str) -> list[str]:
    origins = [item.strip() for item in raw.split(",") if item.strip()]
    return origins or [
        "http://localhost:8000",
        "http://127.0.0.1:8000",
        "http://localhost:5500",
        "http://127.0.0.1:5500",
    ]


@dataclass(frozen=True)
class Settings:
    app_name: str = os.getenv("APP_NAME", "TalentLens AI")
    app_version: str = "1.0.0"
    app_env: str = os.getenv("APP_ENV", "development")
    host: str = os.getenv("HOST", "127.0.0.1")
    port: int = int(os.getenv("PORT", "8000"))
    log_level: str = os.getenv("LOG_LEVEL", "INFO")

    # Security & Upload limits
    cors_origins: list[str] = field(
        default_factory=lambda: _parse_origins(
            os.getenv(
                "CORS_ORIGINS",
                "http://localhost:8000,http://127.0.0.1:8000,http://localhost:5500,http://127.0.0.1:5500",
            )
        )
    )
    max_upload_mb: int = int(os.getenv("MAX_UPLOAD_MB", "5"))
    allowed_extensions: tuple[str, ...] = (".pdf", ".docx", ".txt")
    min_resume_chars: int = 40
    max_resume_chars: int = 50000

    # Directory paths
    root_dir: Path = ROOT_DIR
    backend_dir: Path = BACKEND_DIR
    data_dir: Path = ROOT_DIR / "data"
    frontend_dir: Path = ROOT_DIR / "frontend"
    artifacts_dir: Path = BACKEND_DIR / "artifacts"

    # File paths
    db_path: Path = ROOT_DIR / os.getenv("DATABASE_PATH", "data/talentlens.db")
    roles_csv: Path = ROOT_DIR / "data" / "job_roles.csv"
    skills_json: Path = ROOT_DIR / "data" / "skills_taxonomy.json"
    samples_json: Path = ROOT_DIR / "data" / "sample_resumes.json"
    metrics_json: Path = BACKEND_DIR / "artifacts" / "metrics.json"

    # Explainable ATS rubric weights (must sum to 1.0)
    weight_similarity: float = 0.30
    weight_skill_coverage: float = 0.30
    weight_sections: float = 0.15
    weight_quantified_impact: float = 0.15
    weight_readability_verbs: float = 0.10


settings = Settings()
