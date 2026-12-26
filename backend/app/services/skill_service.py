"""Boundary-aware skill extraction, alias normalization, and gap analysis."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from app.config.settings import settings


class SkillExtractor:
    """Loads categorized skills taxonomy and performs false-positive-safe matching."""

    def __init__(self, taxonomy_path: Path = settings.skills_json) -> None:
        raw = json.loads(taxonomy_path.read_text(encoding="utf-8"))
        self.categories: dict[str, list[str]] = raw["categories"]
        self.aliases: dict[str, str] = {k.lower(): v for k, v in raw.get("aliases", {}).items()}

        # Build reverse lookup: canonical skill -> category
        self.skill_to_category: dict[str, str] = {}
        for category, skills in self.categories.items():
            for skill in skills:
                self.skill_to_category[skill] = category

        self.total_skills: int = len(self.skill_to_category)

        # Precompile regex patterns sorted longest-first to catch multi-word skills cleanly
        terms_to_canonical: list[tuple[str, str]] = []
        for canonical in self.skill_to_category:
            terms_to_canonical.append((canonical.lower(), canonical))
        for alias, canonical in self.aliases.items():
            if canonical in self.skill_to_category:
                terms_to_canonical.append((alias, canonical))

        # Deduplicate while preserving longest-first order
        unique_terms = list({(t, c) for t, c in terms_to_canonical})
        unique_terms.sort(key=lambda pair: len(pair[0]), reverse=True)

        self._patterns: list[tuple[re.Pattern[str], str]] = []
        for term, canonical in unique_terms:
            escaped = re.escape(term)
            # Boundary guards prevent matching short tokens like 'c', 'r', or 'go' inside words
            if term == "c":
                pattern = re.compile(r"(?<![a-zA-Z0-9+#])c(?![a-zA-Z0-9+#/])", re.IGNORECASE)
            elif term == "r":
                pattern = re.compile(r"(?:(?<=,\s)|(?<=\band\s)|(?<=\busing\s)|(?<=\bin\s)|(?<=^))r(?=(?:[,./;\s]|$))")
            elif term == "go":
                pattern = re.compile(r"(?<![a-zA-Z0-9])Go(?![a-zA-Z0-9])")
            else:
                pattern = re.compile(rf"(?<![a-zA-Z0-9+#]){escaped}(?![a-zA-Z0-9+#])", re.IGNORECASE)
            self._patterns.append((pattern, canonical))

    def extract(self, text: str) -> list[str]:
        """Return sorted list of unique canonical skills found in text."""
        if not text:
            return []
        found: set[str] = set()
        for pattern, canonical in self._patterns:
            if canonical in found:
                continue
            if pattern.search(text):
                found.add(canonical)
        return sorted(found, key=lambda s: (self.skill_to_category.get(s, "Z"), s.lower()))

    def group_by_category(self, skills: list[str]) -> list[dict[str, Any]]:
        """Group canonical skills by taxonomy category for UI charts & badges."""
        grouped: dict[str, list[str]] = {}
        for skill in skills:
            cat = self.skill_to_category.get(skill, "Other")
            grouped.setdefault(cat, []).append(skill)
        return [{"category": cat, "skills": sorted(items)} for cat, items in sorted(grouped.items())]

    def compare_with_role(
        self, extracted_skills: list[str], core_skills: list[str], preferred_skills: list[str]
    ) -> dict[str, Any]:
        """Calculate matched/missing core & preferred skills plus coverage ratio (0-100)."""
        found_set = set(extracted_skills)
        matched_core = [s for s in core_skills if s in found_set]
        missing_core = [s for s in core_skills if s not in found_set]
        matched_pref = [s for s in preferred_skills if s in found_set]
        missing_pref = [s for s in preferred_skills if s not in found_set]

        # Weight core skills 75% and preferred skills 25% for realistic readiness score
        core_ratio = len(matched_core) / len(core_skills) if core_skills else 1.0
        pref_ratio = len(matched_pref) / len(preferred_skills) if preferred_skills else 1.0
        coverage_score = round((0.75 * core_ratio + 0.25 * pref_ratio) * 100.0, 1)

        return {
            "matched_core": matched_core,
            "missing_core": missing_core,
            "matched_preferred": matched_pref,
            "missing_preferred": missing_pref,
            "role_skill_coverage": coverage_score,
        }


skill_extractor = SkillExtractor()
