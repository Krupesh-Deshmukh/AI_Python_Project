"""NLP preprocessing, section detection, and resume signal extraction.

Crucial design choice: unlike generic text cleaners that strip every symbol,
this module preserves technically meaningful tokens such as C++, C#, Node.js,
Next.js, CI/CD, and scikit-learn so ML models do not lose domain signal.
"""

from __future__ import annotations

import re
from typing import Any

# Lightweight built-in stopword list avoids brittle runtime NLTK corpus downloads
STOPWORDS: frozenset[str] = frozenset(
    {
        "a", "an", "the", "and", "or", "but", "if", "then", "else", "for", "of", "in",
        "on", "at", "to", "from", "by", "with", "as", "is", "are", "was", "were", "be",
        "been", "being", "have", "has", "had", "do", "does", "did", "will", "would",
        "shall", "should", "can", "could", "may", "might", "must", "that", "this",
        "these", "those", "it", "its", "my", "your", "our", "their", "i", "we", "you",
        "they", "he", "she", "him", "her", "them", "us", "me", "who", "whom", "which",
        "what", "when", "where", "why", "how", "all", "any", "both", "each", "few",
        "more", "most", "other", "some", "such", "no", "nor", "not", "only", "own",
        "same", "so", "than", "too", "very", "just", "also", "about", "into", "over",
        "after", "before", "between", "under", "again", "further", "while", "through",
        "using", "used", "use", "work", "worked", "working", "experience", "experienced",
        "seeking", "looking", "good", "well", "strong", "knowledge", "candidate", "role",
        "team", "company", "project", "projects", "tasks", "task", "ability", "able",
        "including", "etc", "per", "via", "across", "within", "new", "various",
    }
)

ACTION_VERBS: tuple[str, ...] = (
    "accelerated", "achieved", "architected", "automated", "built", "collaborated",
    "configured", "created", "cut", "delivered", "deployed", "designed", "developed",
    "diagnosed", "eliminated", "engineered", "established", "evaluated", "executed",
    "fine-tuned", "forecasted", "implemented", "improved", "increased", "integrated",
    "launched", "led", "lowered", "maintained", "migrated", "modeled", "monitored",
    "optimized", "orchestrated", "owned", "performed", "presented", "provisioned",
    "reduced", "refactored", "resolved", "shipped", "simplified", "streamlined",
    "trained", "transformed", "tuned", "validated", "verified",
)

WEAK_PHRASES: tuple[str, ...] = (
    "responsible for",
    "worked on",
    "helped make",
    "hardworking student",
    "looking for a good job",
    "reputed company",
    "duties included",
    "familiar with",
    "some knowledge of",
    "basic knowledge",
    "assisted with",
)

SECTION_PATTERNS: dict[str, re.Pattern[str]] = {
    "summary": re.compile(r"(?im)^\s*(professional\s+)?(summary|objective|profile|about\s+me)\s*:?\s*$"),
    "skills": re.compile(r"(?im)^\s*(technical\s+|core\s+|key\s+)?skills(\s*&\s*tools)?\s*:?\s*$"),
    "experience": re.compile(r"(?im)^\s*(work\s+|professional\s+|internship\s+)?(experience|employment|career\s+history)\s*:?\s*$"),
    "projects": re.compile(r"(?im)^\s*(key\s+|academic\s+|selected\s+|personal\s+)?projects\s*:?\s*$"),
    "education": re.compile(r"(?im)^\s*(education|academic\s+background|qualifications)\s*:?\s*$"),
    "certifications": re.compile(r"(?im)^\s*(certifications?|licenses?|achievements?|awards?)\s*:?\s*$"),
}

EMAIL_RE = re.compile(r"\b[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}\b")
PHONE_RE = re.compile(r"(?:\+?\d{1,3}[\s\-]?)?(?:\(?\d{3,5}\)?[\s\-]?)?\d{3,5}[\s\-]?\d{4}\b")
PROFILE_LINK_RE = re.compile(r"(?i)\b(linkedin\.com|github\.com|gitlab\.com|portfolio|behance\.net|dribbble\.com)\b")
BULLET_RE = re.compile(r"(?m)^\s*(?:[-*•●▪◦]|\d+[.)])\s+")
METRIC_RE = re.compile(
    r"(?i)(?:\b\d+(?:\.\d+)?\s*%|\$\s*\d[\d,]*(?:\.\d+)?[kmb]?|\b\d[\d,]*\+\s*[a-z]+|"
    r"\b\d+(?:\.\d+)?x\b|\b\d+\s*(?:ms|sec|seconds|hours?|hrs|days|weeks|users|requests|records|rows|pipelines|models|components|tickets|cities)\b|"
    r"\bf1[\s\-]*(?:score)?\s*(?:of\s*)?\d+(?:\.\d+)?%?\b|\bcgpa\s*:?\s*\d+(?:\.\d+)?)"
)


def normalize_whitespace(text: str) -> str:
    """Clean control characters while preserving paragraph/line structure."""
    text = text.replace("\r\n", "\n").replace("\r", "\n").replace("\u00a0", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def clean_for_ml(text: str) -> str:
    """Normalize text for TF-IDF vectorization and Logistic Regression inference.

    Keeps tech-critical symbols (+, #, ., /, -) attached to words so tokens like
    'c++', 'c#', 'node.js', and 'ci/cd' survive vectorization.
    """
    if not text:
        return ""
    lowered = text.lower()
    # Normalize smart punctuation & line breaks to spaces
    lowered = lowered.replace("–", " ").replace("—", " ").replace("|", " ")
    lowered = re.sub(r"https?://\S+", " ", lowered)
    lowered = re.sub(r"\b[a-z0-9._%+\-]+@[a-z0-9.\-]+\.[a-z]{2,}\b", " ", lowered)
    # Remove punctuation except +, #, ., /, - when part of technical terms
    lowered = re.sub(r"[^a-z0-9+#./\-\s]", " ", lowered)
    # Strip leading/trailing dots or slashes from tokens
    tokens = []
    for raw_tok in lowered.split():
        tok = raw_tok.strip(".-/")
        if len(tok) < 1:
            continue
        if tok in STOPWORDS:
            continue
        if tok.isdigit() and len(tok) >= 4:
            continue
        tokens.append(tok)
    return " ".join(tokens)


def extract_keywords(text: str, top_n: int = 25) -> list[str]:
    """Extract informative lowercase keywords (filtering stopwords & noise)."""
    cleaned = clean_for_ml(text)
    freq: dict[str, int] = {}
    for tok in cleaned.split():
        if len(tok) < 2 or tok.isdigit():
            continue
        freq[tok] = freq.get(tok, 0) + 1
    ranked = sorted(freq.items(), key=lambda pair: (-pair[1], pair[0]))
    return [word for word, _ in ranked[:top_n]]


def detect_sections(text: str) -> dict[str, Any]:
    """Detect presence of contact info and standard ATS resume sections."""
    normalized = normalize_whitespace(text)
    contact_email = bool(EMAIL_RE.search(normalized))
    contact_phone = bool(PHONE_RE.search(normalized))
    linkedin_or_github = bool(PROFILE_LINK_RE.search(normalized))

    found: dict[str, bool] = {}
    found_list: list[str] = []
    missing_recommended: list[str] = []

    labels = {
        "summary": "Summary / Objective",
        "skills": "Technical Skills",
        "experience": "Experience",
        "projects": "Projects",
        "education": "Education",
        "certifications": "Certifications",
    }

    for key, pattern in SECTION_PATTERNS.items():
        present = bool(pattern.search(normalized))
        # Subtle fallback if section header sits inline with a colon e.g. "Skills: Python, SQL"
        if not present and re.search(rf"(?im)^\s*(?:technical\s+)?{key}\s*:", normalized):
            present = True
        found[key] = present
        if present:
            found_list.append(labels[key])
        else:
            missing_recommended.append(labels[key])

    if not contact_email:
        missing_recommended.insert(0, "Email Address")
    if not contact_phone:
        missing_recommended.insert(1 if not contact_email else 0, "Phone Number")

    return {
        "contact_email": contact_email,
        "contact_phone": contact_phone,
        "linkedin_or_github": linkedin_or_github,
        "summary": found["summary"],
        "skills": found["skills"],
        "experience": found["experience"],
        "projects": found["projects"],
        "education": found["education"],
        "certifications": found["certifications"],
        "found_sections": found_list,
        "missing_recommended": missing_recommended,
    }


def extract_writing_signals(text: str) -> dict[str, Any]:
    """Measure quantifiable achievements, bullet formatting, action verbs & weak wording."""
    normalized = normalize_whitespace(text)
    lowered = normalized.lower()
    words = re.findall(r"[a-zA-Z0-9+#._/-]+", normalized)
    word_count = len(words)
    bullet_count = len(BULLET_RE.findall(normalized))

    raw_metrics = [m.group(0).strip() for m in METRIC_RE.finditer(normalized)]
    # Deduplicate while preserving order
    unique_metrics: list[str] = []
    seen = set()
    for item in raw_metrics:
        key = item.lower()
        if key not in seen:
            seen.add(key)
            unique_metrics.append(item)

    action_verbs_found = sorted(
        {verb for verb in ACTION_VERBS if re.search(rf"\b{re.escape(verb)}\b", lowered)}
    )
    weak_phrases_found = [phrase for phrase in WEAK_PHRASES if phrase in lowered]

    if 280 <= word_count <= 900:
        readability_band = "Optimal (1–2 page sweet spot)"
    elif 180 <= word_count < 280:
        readability_band = "Slightly Brief (add project impact details)"
    elif word_count < 180:
        readability_band = "Too Short (under-specified for ATS)"
    else:
        readability_band = "Dense / Long (consider tightening bullets)"

    return {
        "word_count": word_count,
        "bullet_count": bullet_count,
        "quantified_metrics_count": len(unique_metrics),
        "quantified_examples": unique_metrics[:8],
        "action_verbs_found": action_verbs_found[:16],
        "weak_phrases_found": weak_phrases_found,
        "readability_band": readability_band,
    }
