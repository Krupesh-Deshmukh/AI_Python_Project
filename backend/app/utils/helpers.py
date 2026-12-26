"""General-purpose safe utility helpers."""

from __future__ import annotations

import re
from pathlib import Path


def sanitize_filename(name: str | None) -> str:
    """Strip directory traversal characters and keep a clean display filename."""
    if not name:
        return "uploaded_resume"
    base = Path(name).name
    cleaned = re.sub(r"[^a-zA-Z0-9._\- ]+", "_", base).strip()
    return cleaned[:100] or "uploaded_resume"


def infer_candidate_label(text: str, explicit_label: str | None = None, filename: str | None = None) -> str:
    """Infer a concise human-readable label for analysis history."""
    if explicit_label and explicit_label.strip():
        return explicit_label.strip()[:80]

    # Try first non-empty line if it looks like a person's name
    for line in text.splitlines():
        candidate = line.strip()
        if not candidate:
            continue
        if len(candidate) <= 45 and not re.search(r"[@:/\\|0-9]", candidate):
            words = candidate.split()
            if 1 <= len(words) <= 4:
                return candidate
        break

    if filename:
        stem = Path(filename).stem.replace("_", " ").replace("-", " ").strip()
        if stem:
            return stem[:60]

    return "Candidate Profile"


def compute_ats_grade(score: float) -> str:
    """Map numeric ATS score (0-100) to an intuitive readiness band."""
    if score >= 85:
        return "A+ (Recruiter Ready)"
    if score >= 75:
        return "A (Strong Match)"
    if score >= 62:
        return "B (Good — Minor Gaps)"
    if score >= 48:
        return "C (Needs Tailoring)"
    return "D (Major Improvements Needed)"
