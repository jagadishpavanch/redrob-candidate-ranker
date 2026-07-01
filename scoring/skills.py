"""
Component 2: Skills Match with Trust Verification

The JD warns: keyword matching is a trap. The dataset contains candidates with
perfect AI keyword lists but non-tech titles (Marketing Manager, HR Manager).

Key insight: Trust multiplier based on (proficiency, endorsements, duration_months).
- "expert" + 0 endorsements + 0 duration = likely fake/stuffed → low trust
- "advanced" + 20+ endorsements + 24+ months = verified → high trust
"""

from config import (
    SKILLS_TIER_A, SKILLS_TIER_B, SKILLS_TIER_C, SKILLS_TIER_D,
    SKILL_TIER_WEIGHTS,
)
from utils import normalize_text, clamp, safe_get


def _classify_skill(skill_name):
    """
    Classify a skill into tier A/B/C/D.
    Returns tier letter and weight.
    """
    name = normalize_text(skill_name)
    if not name:
        return "D", 0.0

    if name in SKILLS_TIER_A or any(s in name for s in SKILLS_TIER_A):
        return "A", SKILL_TIER_WEIGHTS["A"]
    if name in SKILLS_TIER_B or any(s in name for s in SKILLS_TIER_B):
        return "B", SKILL_TIER_WEIGHTS["B"]
    if name in SKILLS_TIER_C or any(s in name for s in SKILLS_TIER_C):
        return "C", SKILL_TIER_WEIGHTS["C"]
    # Check if any tier D pattern is in the name
    if name in SKILLS_TIER_D or any(s in name for s in SKILLS_TIER_D):
        return "D", SKILL_TIER_WEIGHTS["D"]

    # Unknown skill — give small positive score (might be relevant)
    return "C", 0.15


def _trust_multiplier(proficiency, endorsements, duration_months):
    """
    Compute a trust multiplier [0.1, 1.0] for a skill claim.
    
    High trust: endorsed by peers, used for long time, reasonable proficiency
    Low trust: claims expert with no endorsements and no usage duration
    """
    prof_map = {"beginner": 0.3, "intermediate": 0.5, "advanced": 0.8, "expert": 1.0}
    prof_val = prof_map.get(proficiency, 0.3)

    # Endorsement trust: 0+ endorsements → scale up
    endorse_trust = min(1.0, endorsements / 15.0) if endorsements > 0 else 0.1

    # Duration trust: longer usage → more credible
    dur = duration_months if duration_months else 0
    duration_trust = min(1.0, dur / 24.0) if dur > 0 else 0.1

    # Detect suspicious: expert/advanced claims with no backing
    if prof_val >= 0.8 and endorsements == 0 and dur == 0:
        return 0.05  # Almost certainly fake

    if prof_val >= 0.8 and endorsements <= 1 and dur <= 3:
        return 0.15  # Suspicious

    # Weighted combination
    trust = (endorse_trust * 0.4 + duration_trust * 0.4 + prof_val * 0.2)
    return clamp(trust, 0.1, 1.0)


def score_skills(candidate):
    """
    Compute skills match score with trust verification.
    Returns: (score [0, 1], details dict)
    """
    skills = safe_get(candidate, "skills", default=[])

    if not skills:
        return 0.0, {"tier_a_count": 0, "tier_b_count": 0, "total_skills": 0, "final": 0.0}

    tier_counts = {"A": 0, "B": 0, "C": 0, "D": 0}
    weighted_sum = 0.0
    max_possible = 0.0
    suspicious_count = 0

    skill_details = []

    for skill in skills:
        name = safe_get(skill, "name", default="")
        proficiency = safe_get(skill, "proficiency", default="beginner")
        endorsements = safe_get(skill, "endorsements", default=0)
        duration = safe_get(skill, "duration_months", default=0)

        tier, tier_weight = _classify_skill(name)
        tier_counts[tier] += 1

        trust = _trust_multiplier(proficiency, endorsements, duration)

        # Only count A, B, C skills (D is irrelevant, weight=0)
        if tier_weight > 0:
            contribution = tier_weight * trust
            weighted_sum += contribution
            max_possible += tier_weight  # Perfect trust would give full weight

        if trust < 0.2 and proficiency in ("advanced", "expert"):
            suspicious_count += 1

    # Normalize: we want a score relative to what a "perfect" candidate looks like
    # A perfect candidate might have ~5 Tier A skills + ~5 Tier B skills
    # That's about 5*1.0 + 5*0.65 = 8.25 max weighted sum
    ideal_max = 8.0
    raw_score = weighted_sum / ideal_max

    # Penalty for too many irrelevant skills (signal of keyword stuffing)
    if tier_counts["D"] > 5:
        raw_score *= 0.9  # Slight penalty for lots of noise

    # Penalty for suspicious skill claims
    if suspicious_count >= 3:
        raw_score *= 0.7  # Multiple fake-looking claims

    final = clamp(raw_score, 0.0, 1.0)

    # Also compute assessment score bonus from redrob_signals
    redrob = safe_get(candidate, "redrob_signals", default={})
    assessments = safe_get(redrob, "skill_assessment_scores", default={})

    # Check if any assessments overlap with Tier A/B skills
    assessment_bonus = 0.0
    if assessments:
        for skill_name, score in assessments.items():
            tier, _ = _classify_skill(skill_name)
            if tier in ("A", "B") and score >= 70:
                assessment_bonus += 0.03  # Small bonus per high-scoring relevant assessment
        assessment_bonus = min(assessment_bonus, 0.10)

    final = clamp(final + assessment_bonus, 0.0, 1.0)

    details = {
        "tier_a_count": tier_counts["A"],
        "tier_b_count": tier_counts["B"],
        "tier_c_count": tier_counts["C"],
        "tier_d_count": tier_counts["D"],
        "total_skills": len(skills),
        "suspicious_count": suspicious_count,
        "weighted_sum": round(weighted_sum, 3),
        "assessment_bonus": round(assessment_bonus, 3),
        "final": round(final, 3),
    }

    return final, details
