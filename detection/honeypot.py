"""
Honeypot Detection

The dataset contains ~80 honeypot candidates with "subtly impossible profiles."
Examples from submission_spec:
  - 8 years of experience at a company founded 3 years ago
  - "expert" proficiency in 10 skills with 0 years used

If >10% of top-100 are honeypots → disqualified.

Strategy: Compute a honeypot risk score [0, 1]. High risk → exclude from top-100.
"""

from config import HONEYPOT
from utils import safe_get, clamp


def _check_experience_tenure_mismatch(candidate):
    """
    Check if claimed years_of_experience is wildly inconsistent with
    sum of career_history durations.
    """
    profile = safe_get(candidate, "profile", default={})
    career = safe_get(candidate, "career_history", default=[])

    claimed_years = safe_get(profile, "years_of_experience", default=0)
    if not career or claimed_years <= 0:
        return 0.0

    total_months = sum(
        safe_get(role, "duration_months", default=0) for role in career
    )
    actual_years = total_months / 12.0

    if actual_years <= 0:
        return 0.3  # No duration data — mildly suspicious

    ratio = claimed_years / actual_years
    if ratio >= HONEYPOT["experience_tenure_ratio_threshold"]:
        return 0.5  # Claims way more experience than career shows

    return 0.0


def _check_impossible_skills(candidate):
    """
    Check for impossible skill claims:
    - Multiple "expert" skills with 0 endorsements AND 0 duration
    - More "expert" skills than is reasonable
    """
    skills = safe_get(candidate, "skills", default=[])
    if not skills:
        return 0.0

    risk = 0.0
    expert_count = 0
    zero_duration_expert = 0
    zero_endorsement_expert = 0

    for skill in skills:
        proficiency = safe_get(skill, "proficiency", default="")
        endorsements = safe_get(skill, "endorsements", default=0)
        duration = safe_get(skill, "duration_months", default=0)

        if proficiency in ("expert", "advanced"):
            expert_count += 1
            if endorsements == 0 and duration == 0:
                zero_duration_expert += 1
            elif endorsements == 0:
                zero_endorsement_expert += 1

    # Multiple expert skills with no backing
    if zero_duration_expert >= HONEYPOT["zero_duration_expert_threshold"]:
        risk += 0.4

    # Too many expert/advanced skills
    if expert_count > HONEYPOT["max_expert_skills_reasonable"]:
        risk += 0.2

    # Expert claims with zero endorsements
    if zero_endorsement_expert >= HONEYPOT["expert_skills_no_endorsement_threshold"]:
        risk += 0.2

    return min(risk, 0.8)


def _check_profile_inconsistency(candidate):
    """
    Check for mismatches between title, skills, and career descriptions.
    E.g., title = "Marketing Manager" but skills are all AI/ML.
    """
    profile = safe_get(candidate, "profile", default={})
    skills = safe_get(candidate, "skills", default=[])
    career = safe_get(candidate, "career_history", default=[])

    title = safe_get(profile, "current_title", default="").lower()
    headline = safe_get(profile, "headline", default="").lower()

    # Non-tech title with AI skills
    non_tech_titles = [
        "marketing manager", "hr manager", "accountant",
        "sales executive", "graphic designer", "content writer",
        "operations manager", "customer support",
    ]

    ai_skill_names = [
        "nlp", "machine learning", "deep learning", "pytorch",
        "tensorflow", "transformers", "embeddings", "faiss",
        "llm", "fine-tuning", "rag", "computer vision",
        "neural networks", "reinforcement learning",
    ]

    is_non_tech_title = any(nt in title for nt in non_tech_titles)

    if is_non_tech_title:
        # Count AI skills
        ai_skill_count = 0
        for skill in skills:
            name = safe_get(skill, "name", default="").lower()
            if any(ai in name for ai in ai_skill_names):
                ai_skill_count += 1

        if ai_skill_count >= 5:
            # Non-tech title but lots of AI skills → suspicious (keyword stuffer or honeypot)
            return 0.3
        elif ai_skill_count >= 3:
            return 0.15

    # Check career description mismatch with title
    if career:
        for role in career:
            role_title = safe_get(role, "title", default="").lower()
            desc = safe_get(role, "description", default="").lower()

            # Title says one thing, description says something completely different
            # e.g., title = "Operations Manager" but desc talks about ML models
            if any(nt in role_title for nt in non_tech_titles):
                desc_ai_count = sum(1 for kw in ai_skill_names if kw in desc)
                if desc_ai_count >= 4:
                    return 0.2  # Suspicious mismatch

    return 0.0


def _check_timeline_impossibility(candidate):
    """
    Check for timeline impossibilities:
    - Current role duration > years_of_experience
    - Overlapping roles that are impossible
    """
    profile = safe_get(candidate, "profile", default={})
    career = safe_get(candidate, "career_history", default=[])

    years_exp = safe_get(profile, "years_of_experience", default=0)

    for role in career:
        duration_months = safe_get(role, "duration_months", default=0)
        if duration_months > (years_exp * 12 + 24):  # Allow 2-year margin
            return 0.3  # Single role longer than entire claimed career

    return 0.0


def compute_honeypot_risk(candidate):
    """
    Compute overall honeypot risk score.
    Returns: (risk [0, 1], details dict)
    
    Risk > HONEYPOT["risk_score_exclusion"] → candidate should be excluded from top-100.
    """
    exp_risk = _check_experience_tenure_mismatch(candidate)
    skill_risk = _check_impossible_skills(candidate)
    consistency_risk = _check_profile_inconsistency(candidate)
    timeline_risk = _check_timeline_impossibility(candidate)

    # Weighted combination — skill impossibilities are the strongest signal
    total_risk = (
        exp_risk * 0.25 +
        skill_risk * 0.35 +
        consistency_risk * 0.25 +
        timeline_risk * 0.15
    )

    # If multiple risk factors fire, amplify
    risk_count = sum(1 for r in [exp_risk, skill_risk, consistency_risk, timeline_risk] if r > 0.1)
    if risk_count >= 3:
        total_risk = min(total_risk * 1.5, 1.0)
    elif risk_count >= 2:
        total_risk = min(total_risk * 1.2, 1.0)

    final_risk = clamp(total_risk, 0.0, 1.0)

    details = {
        "experience_mismatch_risk": round(exp_risk, 3),
        "impossible_skills_risk": round(skill_risk, 3),
        "consistency_risk": round(consistency_risk, 3),
        "timeline_risk": round(timeline_risk, 3),
        "risk_factors_count": risk_count,
        "final_risk": round(final_risk, 3),
        "flagged": final_risk >= HONEYPOT["risk_score_exclusion"],
    }

    return final_risk, details
