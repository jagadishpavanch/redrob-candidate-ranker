"""
Component 3: Experience Fit Scoring

JD says 5-9 years, but explicitly notes this is flexible.
Also considers how much of the experience is in AI/ML.
"""

from config import EXPERIENCE_RANGES, CAREER_AI_KEYWORDS
from utils import safe_get, clamp, count_keyword_matches


def _years_fit_score(years):
    """Score based on years of experience vs JD range."""
    if years is None:
        return 0.3

    for min_y, max_y, score in EXPERIENCE_RANGES:
        if min_y <= years <= max_y:
            return score

    # Fallback
    return 0.2


def _ai_experience_ratio(career_history):
    """
    Estimate what fraction of career is in AI/ML-related work.
    Returns [0, 1] — higher means more AI/ML exposure.
    """
    if not career_history:
        return 0.0

    total_months = 0
    ai_months = 0

    for role in career_history:
        duration = safe_get(role, "duration_months", default=0)
        description = safe_get(role, "description", default="")
        total_months += duration

        ai_hits = count_keyword_matches(description, CAREER_AI_KEYWORDS)
        if ai_hits >= 3:
            ai_months += duration
        elif ai_hits >= 1:
            ai_months += duration * 0.5

    if total_months == 0:
        return 0.0

    return min(1.0, ai_months / total_months)


def _recency_bonus(career_history):
    """
    Bonus for recent AI/ML work (current or most recent role).
    The JD wants people who "write code" recently.
    """
    if not career_history:
        return 0.0

    # Find current or most recent role
    current = None
    for role in career_history:
        if safe_get(role, "is_current", default=False):
            current = role
            break

    if current is None and career_history:
        current = career_history[0]  # Usually first in list is most recent

    if current:
        desc = safe_get(current, "description", default="")
        ai_hits = count_keyword_matches(desc, CAREER_AI_KEYWORDS)
        if ai_hits >= 5:
            return 0.15  # Strong recent AI/ML work
        elif ai_hits >= 2:
            return 0.08
        elif ai_hits >= 1:
            return 0.03

    return 0.0


def score_experience(candidate):
    """
    Compute experience fit score.
    Returns: (score [0, 1], details dict)
    """
    profile = safe_get(candidate, "profile", default={})
    career_history = safe_get(candidate, "career_history", default=[])

    years = safe_get(profile, "years_of_experience", default=None)
    years_score = _years_fit_score(years)
    ai_ratio = _ai_experience_ratio(career_history)
    recency = _recency_bonus(career_history)

    # Combine: years fit (50%), AI ratio (35%), recency (15%)
    raw_score = (years_score * 0.50) + (ai_ratio * 0.35) + (recency * 0.15)
    final = clamp(raw_score, 0.0, 1.0)

    details = {
        "years": years,
        "years_score": round(years_score, 3),
        "ai_ratio": round(ai_ratio, 3),
        "recency_bonus": round(recency, 3),
        "final": round(final, 3),
    }

    return final, details
