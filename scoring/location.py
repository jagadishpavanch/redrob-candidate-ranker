"""
Component 4: Location Fit Scoring

JD: Pune/Noida preferred (Hybrid), Hyderabad/Mumbai/Delhi NCR welcome.
Outside India: case-by-case, no visa sponsorship.
"""

from config import (
    LOCATION_PREFERRED, LOCATION_WELCOME, LOCATION_SCORES,
)
from utils import normalize_text, safe_get, clamp


def _classify_location(location, country, willing_to_relocate):
    """
    Classify candidate location and return score.
    """
    loc = normalize_text(location)
    ctry = normalize_text(country)

    # Check preferred cities
    for city in LOCATION_PREFERRED:
        if city in loc:
            return LOCATION_SCORES["preferred"], "preferred"

    # Check welcome cities
    for city in LOCATION_WELCOME:
        if city in loc:
            return LOCATION_SCORES["welcome"], "welcome"

    # Check if in India
    if ctry == "india" or "india" in loc:
        score = LOCATION_SCORES["india_other"]
        if willing_to_relocate:
            score += 0.10  # Relocation bonus
        return min(1.0, score), "india_other"

    # Outside India
    score = LOCATION_SCORES["outside_india"]
    if willing_to_relocate:
        score += 0.10
    return min(1.0, score), "outside_india"


def score_location(candidate):
    """
    Compute location fit score.
    Returns: (score [0, 1], details dict)
    """
    profile = safe_get(candidate, "profile", default={})
    redrob = safe_get(candidate, "redrob_signals", default={})

    location = safe_get(profile, "location", default="")
    country = safe_get(profile, "country", default="")
    willing_to_relocate = safe_get(redrob, "willing_to_relocate", default=False)

    score, category = _classify_location(location, country, willing_to_relocate)
    final = clamp(score, 0.0, 1.0)

    details = {
        "location": location,
        "country": country,
        "category": category,
        "willing_to_relocate": willing_to_relocate,
        "final": round(final, 3),
    }

    return final, details
