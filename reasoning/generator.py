"""
Reasoning Generator

Produces specific, fact-based reasoning for each ranked candidate.

Rules from submission_spec (Stage 4 checks):
  ✓ Reference specific facts from candidate profile
  ✓ Connect to specific JD requirements
  ✓ Acknowledge gaps honestly
  ✓ Variation — no templated/identical strings
  ✗ No hallucination (every claim must be in profile)
  ✗ Reasoning tone must match rank
"""

from utils import safe_get, normalize_text
from config import (
    SKILLS_TIER_A, SKILLS_TIER_B, SERVICES_COMPANIES,
    CAREER_AI_KEYWORDS,
)


def _get_top_relevant_skills(candidate, max_skills=4):
    """Extract the most JD-relevant skills from candidate."""
    skills = safe_get(candidate, "skills", default=[])
    relevant = []

    for skill in skills:
        name = safe_get(skill, "name", default="")
        name_lower = normalize_text(name)
        proficiency = safe_get(skill, "proficiency", default="beginner")

        is_tier_a = any(s in name_lower for s in SKILLS_TIER_A) or name_lower in SKILLS_TIER_A
        is_tier_b = any(s in name_lower for s in SKILLS_TIER_B) or name_lower in SKILLS_TIER_B

        if is_tier_a:
            relevant.append((name, proficiency, "core"))
        elif is_tier_b:
            relevant.append((name, proficiency, "supporting"))

    # Sort: core first, then by proficiency
    prof_order = {"expert": 0, "advanced": 1, "intermediate": 2, "beginner": 3}
    relevant.sort(key=lambda x: (0 if x[2] == "core" else 1, prof_order.get(x[1], 4)))

    return relevant[:max_skills]


def _get_career_highlights(candidate):
    """Extract notable career facts for reasoning."""
    career = safe_get(candidate, "career_history", default=[])
    highlights = []

    for role in career:
        desc = safe_get(role, "description", default="")
        title = safe_get(role, "title", default="")
        company = safe_get(role, "company", default="")

        if not desc:
            continue

        desc_lower = desc.lower()
        ai_count = sum(1 for kw in CAREER_AI_KEYWORDS if kw in desc_lower)

        if ai_count >= 3:
            # Extract a short highlight
            if "production" in desc_lower or "deployed" in desc_lower:
                highlights.append(f"production AI/ML work as {title} at {company}")
            elif "pipeline" in desc_lower:
                highlights.append(f"built data/ML pipelines at {company}")
            elif "ranking" in desc_lower or "retrieval" in desc_lower or "search" in desc_lower:
                highlights.append(f"search/ranking system experience at {company}")
            elif "embedding" in desc_lower or "vector" in desc_lower:
                highlights.append(f"embeddings/vector systems at {company}")
            elif "model" in desc_lower:
                highlights.append(f"ML model development at {company}")
            else:
                highlights.append(f"AI/ML work at {company}")
        elif ai_count >= 1:
            highlights.append(f"some ML exposure as {title} at {company}")

    return highlights[:3]


def _get_concerns(candidate, score_details):
    """Identify honest concerns about the candidate."""
    concerns = []

    profile = safe_get(candidate, "profile", default={})
    redrob = safe_get(candidate, "redrob_signals", default={})

    # Notice period
    notice = safe_get(redrob, "notice_period_days", default=0)
    if notice > 90:
        concerns.append(f"long notice period ({notice} days)")
    elif notice > 60:
        concerns.append(f"notice period {notice} days")

    # Location
    country = safe_get(profile, "country", default="")
    location = safe_get(profile, "location", default="")
    if country.lower() != "india":
        concerns.append(f"located outside India ({location}, {country})")

    # Response rate
    response_rate = safe_get(redrob, "recruiter_response_rate", default=0)
    if response_rate < 0.2:
        concerns.append(f"low recruiter response rate ({response_rate:.0%})")

    # Activity
    last_active = safe_get(redrob, "last_active_date", default="")
    if last_active and last_active < "2025-12-01":
        concerns.append("hasn't been active recently")

    # Services company
    current_company = normalize_text(safe_get(profile, "current_company", default=""))
    if any(svc in current_company for svc in SERVICES_COMPANIES):
        concerns.append("currently at services/consulting company")

    # Experience too low or too high
    years = safe_get(profile, "years_of_experience", default=0)
    if years < 3:
        concerns.append(f"only {years:.1f} years of experience")
    elif years > 15:
        concerns.append(f"may be overqualified ({years:.1f} years)")

    # Open to work
    if not safe_get(redrob, "open_to_work_flag", default=False):
        concerns.append("not marked as open to work")

    return concerns[:2]  # Max 2 concerns per candidate


def generate_reasoning(candidate, rank, final_score, score_details):
    """
    Generate a specific, fact-based reasoning string for a ranked candidate.
    
    Returns: reasoning string (1-2 sentences)
    """
    profile = safe_get(candidate, "profile", default={})
    redrob = safe_get(candidate, "redrob_signals", default={})

    title = safe_get(profile, "current_title", default="Unknown")
    company = safe_get(profile, "current_company", default="Unknown")
    years = safe_get(profile, "years_of_experience", default=0)
    location = safe_get(profile, "location", default="Unknown")
    country = safe_get(profile, "country", default="")

    # Get relevant skills
    top_skills = _get_top_relevant_skills(candidate)
    skills_str = ""
    if top_skills:
        skill_names = [s[0] for s in top_skills]
        core_count = sum(1 for s in top_skills if s[2] == "core")
        skills_str = f"{core_count} core AI skills ({', '.join(skill_names[:3])})"
    else:
        skills_str = "limited directly relevant AI/ML skills"

    # Get career highlights
    highlights = _get_career_highlights(candidate)

    # Get concerns
    concerns = _get_concerns(candidate, score_details)

    # Build reasoning — vary structure based on rank tier
    parts = []

    # Opening: title + experience
    parts.append(f"{title} with {years:.1f}y experience at {company}")

    # Strength section
    if highlights:
        parts.append(highlights[0])
    elif top_skills:
        parts.append(f"with {skills_str}")

    # JD connection
    response_rate = safe_get(redrob, "recruiter_response_rate", default=0)

    if rank <= 10:
        # Top tier — emphasize strong fit
        if highlights:
            parts.append(f"strong fit for AI Engineering role")
        parts.append(f"response rate {response_rate:.0%}")
    elif rank <= 30:
        # Strong candidates
        if top_skills and len(top_skills) >= 2:
            parts.append(f"{skills_str}")
        parts.append(f"response rate {response_rate:.0%}")
    elif rank <= 60:
        # Mid-tier
        parts.append(f"{skills_str}")
        if concerns:
            parts.append(concerns[0])
    else:
        # Lower tier — be honest about gaps
        if concerns:
            parts.append("; ".join(concerns))
        else:
            parts.append("marginal fit based on overall profile")

    # Assemble
    reasoning = "; ".join(parts)

    # Ensure it's not too long (submission format — 1-2 sentences)
    if len(reasoning) > 300:
        reasoning = reasoning[:297] + "..."

    return reasoning
