"""Machine Learning inference service: TF-IDF similarity & career-track classification.

Loads trained joblib artifacts produced by `backend/scripts/train_model.py`.
If artifacts are missing, automatically raises a clear instruction or trains on
demand during startup so the app remains smooth to run on a fresh laptop.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity

from app.config.settings import settings
from app.services.nlp_service import clean_for_ml, extract_keywords


class MLService:
    """Provides genuine ML predictions and cosine similarity scoring."""

    def __init__(self) -> None:
        self.model_loaded: bool = False
        self.classifier = None
        self.similarity_vectorizer = None
        self.role_names: list[str] = []
        self.role_matrix = None
        self.roles_df: pd.DataFrame | None = None
        self.roles_map: dict[str, dict[str, Any]] = {}
        self.metrics: dict[str, Any] = {}
        self.load()

    def load(self) -> None:
        """Load role metadata, trained ML artifacts, and saved evaluation metrics."""
        self.roles_df = pd.read_csv(settings.roles_csv)
        self.roles_map = {}
        for _, row in self.roles_df.iterrows():
            role_name = str(row["role"])
            self.roles_map[role_name] = {
                "role": role_name,
                "category": str(row["category"]),
                "description": str(row["description"]),
                "core_skills": [s.strip() for s in str(row["core_skills"]).split("|") if s.strip()],
                "preferred_skills": [s.strip() for s in str(row["preferred_skills"]).split("|") if s.strip()],
                "keywords": str(row["keywords"]),
            }

        clf_path = settings.artifacts_dir / "role_classifier.joblib"
        vec_path = settings.artifacts_dir / "similarity_vectorizer.joblib"
        role_vec_path = settings.artifacts_dir / "role_vectors.joblib"

        if not (clf_path.exists() and vec_path.exists() and role_vec_path.exists()):
            train_script = settings.backend_dir / "scripts" / "train_model.py"
            if train_script.exists():
                subprocess.run([sys.executable, str(train_script)], check=True)

        self.classifier = joblib.load(clf_path)
        self.similarity_vectorizer = joblib.load(vec_path)
        role_bundle = joblib.load(role_vec_path)
        self.role_names = list(role_bundle["role_names"])
        self.role_matrix = role_bundle["role_matrix"]

        if settings.metrics_json.exists():
            self.metrics = json.loads(settings.metrics_json.read_text(encoding="utf-8"))

        self.model_loaded = True

    def list_roles(self) -> list[dict[str, Any]]:
        return list(self.roles_map.values())

    def get_role_profile(self, role_name: str | None) -> dict[str, Any] | None:
        if not role_name:
            return None
        target = role_name.strip().lower()
        for name, info in self.roles_map.items():
            if name.lower() == target:
                return info
        return None

    def predict_roles(self, resume_text: str) -> list[dict[str, Any]]:
        """Score every career role using both Logistic Regression probabilities and TF-IDF cosine similarity."""
        cleaned = clean_for_ml(resume_text)
        if not cleaned:
            cleaned = resume_text.lower()

        # 1. Supervised classifier probabilities (sum to ~1.0)
        probs = self.classifier.predict_proba([cleaned])[0]
        prob_by_role = {
            str(role): float(prob) for role, prob in zip(self.classifier.classes_, probs)
        }

        # 2. Unsupervised TF-IDF cosine similarity against each role profile
        resume_vec = self.similarity_vectorizer.transform([cleaned])
        sims = cosine_similarity(resume_vec, self.role_matrix)[0]
        sim_by_role = {role: float(sim) for role, sim in zip(self.role_names, sims)}

        # Combine both signals transparently:
        # 55% calibrated classifier probability + 45% rescaled cosine similarity
        # (raw TF-IDF cosine on short-vs-long docs typically spans 0.05–0.55)
        results: list[dict[str, Any]] = []
        for role_name, info in self.roles_map.items():
            p = prob_by_role.get(role_name, 0.0)
            raw_sim = sim_by_role.get(role_name, 0.0)
            sim_pct = min(100.0, raw_sim * 100.0)
            combined = min(100.0, (0.55 * (p * 100.0)) + (0.45 * min(100.0, raw_sim * 180.0)))
            results.append(
                {
                    "role": role_name,
                    "category": info["category"],
                    "classifier_probability": round(p * 100.0, 2),
                    "profile_similarity": round(sim_pct, 2),
                    "combined_match": round(combined, 1),
                    "description": info["description"],
                }
            )

        results.sort(key=lambda item: (-item["combined_match"], -item["classifier_probability"]))
        return results

    def compute_jd_similarity(self, resume_text: str, job_description: str) -> tuple[float, list[str]]:
        """Compute exact TF-IDF cosine similarity (0–100) between resume and custom JD.

        Also returns top informative keywords present in the JD that are absent from the resume.
        """
        clean_resume = clean_for_ml(resume_text)
        clean_jd = clean_for_ml(job_description)
        if not clean_resume or not clean_jd:
            return 0.0, []

        matrix = self.similarity_vectorizer.transform([clean_resume, clean_jd])
        raw_sim = float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0])
        # Clamp strictly to [0, 100]
        score = round(max(0.0, min(100.0, raw_sim * 100.0)), 1)

        resume_tokens = set(clean_resume.split())
        jd_keywords = extract_keywords(job_description, top_n=28)
        missing_keywords = [
            kw for kw in jd_keywords if kw not in resume_tokens and len(kw) >= 3
        ][:12]
        return score, missing_keywords


ml_service = MLService()
