"""
Component 5: Education Scoring

JD doesn't emphasize education heavily — lowest weight component (0.05).
CS/AI/ML fields preferred, institution tier gives small bonus.
"""

from config import (
    EDUCATION_FIELDS_PRIMARY, EDUCATION_FIELDS_ADJACENT,
    EDUCATION_FIELDS_ENGINEERING, INSTITUTION_TIER_SCORES,
)
from utils import normalize_text, safe_get, clamp


def _field_score(field_of_study):
    """Score education field relevance."""
    field = normalize_text(field_of_study)
    if not field:
        return 0.3

    for f in EDUCATION_FIELDS_PRIMARY:
        if f in field:
            return 1.0

    for f in EDUCATION_FIELDS_ADJACENT:
        if f in field:
            return 0.7

    for f in EDUCATION_FIELDS_ENGINEERING:
        if f in field:
            return 0.4

    return 0.3


def _degree_level_score(degree):
    """Score based on degree level."""
    d = normalize_text(degree)
    if not d:
        return 0.3

    if any(term in d for term in ["ph.d", "phd", "doctorate"]):
        return 1.0
    if any(term in d for term in ["m.tech", "mtech", "m.e.", "m.s.", "m.sc", "msc", "master", "mba"]):
        return 0.8
    if any(term in d for term in ["b.tech", "btech", "b.e.", "b.sc", "bsc", "bachelor"]):
        return 0.6
    if any(term in d for term in ["diploma", "certificate"]):
        return 0.3

    return 0.5


def score_education(candidate):
    """
    Compute education score.
    Returns: (score [0, 1], details dict)
    """
    education = safe_get(candidate, "education", default=[])
    certifications = safe_get(candidate, "certifications", default=[])

    if not education:
        return 0.2, {"degrees": 0, "final": 0.2}

    # Take the best education entry
    best_score = 0.0
    best_tier = "unknown"

    for edu in education:
        field = safe_get(edu, "field_of_study", default="")
        degree = safe_get(edu, "degree", default="")
        tier = safe_get(edu, "tier", default="unknown")

        fs = _field_score(field)
        ds = _degree_level_score(degree)
        tier_score = INSTITUTION_TIER_SCORES.get(tier, 0.4)

        # Combine: field (50%), degree level (30%), institution (20%)
        edu_score = fs * 0.50 + ds * 0.30 + tier_score * 0.20

        if edu_score > best_score:
            best_score = edu_score
            best_tier = tier

    # Certification bonus (small)
    cert_bonus = 0.0
    if certifications:
        ai_certs = [
            "aws", "google", "azure", "ml", "ai", "deep learning",
            "tensorflow", "pytorch", "data science",
        ]
        for cert in certifications:
            cert_name = normalize_text(safe_get(cert, "name", default=""))
            if any(kw in cert_name for kw in ai_certs):
                cert_bonus += 0.03
        cert_bonus = min(cert_bonus, 0.08)

    final = clamp(best_score + cert_bonus, 0.0, 1.0)

    details = {
        "degrees": len(education),
        "best_tier": best_tier,
        "cert_bonus": round(cert_bonus, 3),
        "final": round(final, 3),
    }

    return final, details
