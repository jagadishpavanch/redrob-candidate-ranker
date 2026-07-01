"""
Component 1: Title & Career Relevance Scoring

This is the HEAVIEST weighted component (0.30) because the JD explicitly warns
that keyword matching on skills is a trap. The title and career history reveal
what someone ACTUALLY does.

Scoring logic:
  - Current title relevance (AI/ML > Adjacent Tech > Non-Tech)
  - Career history description analysis (keyword-based semantic proxy)
  - Product vs services company detection
  - Anti-pattern detection (title-chasing, career-long consulting)
"""

from config import (
    TITLE_TIER_1, TITLE_TIER_2, TITLE_NON_TECH,
    SERVICES_COMPANIES, PRODUCT_COMPANIES,
    CAREER_AI_KEYWORDS, CAREER_PRODUCT_KEYWORDS, CAREER_NON_TECH_KEYWORDS,
)
from utils import normalize_text, count_keyword_matches, clamp, safe_get


def _title_score(title):
    """Score a job title against the JD requirements."""
    t = normalize_text(title)
    if not t:
        return 0.1

    # Check Tier 1 (direct AI/ML match)
    for pattern in TITLE_TIER_1:
        if pattern in t:
            # Bonus for senior/lead/principal
            seniority_bonus = 0.0
            if any(s in t for s in ["senior", "lead", "principal", "staff"]):
                seniority_bonus = 0.05
            return min(1.0, 0.95 + seniority_bonus)

    # Check Tier 2 (adjacent tech)
    for pattern in TITLE_TIER_2:
        if pattern in t:
            seniority_bonus = 0.0
            if any(s in t for s in ["senior", "lead", "principal", "staff"]):
                seniority_bonus = 0.05
            return min(1.0, 0.60 + seniority_bonus)

    # Check explicit non-tech titles
    for pattern in TITLE_NON_TECH:
        if pattern in t:
            return 0.08

    # Unknown title — give modest score
    return 0.30


def _company_type_score(company_name):
    """
    Classify company as product, services, or unknown.
    Returns: (score, type_str)
    """
    c = normalize_text(company_name)
    if not c:
        return 0.5, "unknown"

    for svc in SERVICES_COMPANIES:
        if svc in c:
            return 0.25, "services"

    for prod in PRODUCT_COMPANIES:
        if prod in c:
            return 1.0, "product"

    # Unknown companies get neutral score
    # Fictional companies in dataset (Dunder Mifflin, Acme Corp, etc.)
    # are treated as neutral
    return 0.5, "unknown"


def _career_description_analysis(career_history):
    """
    Analyze career descriptions for AI/ML production work signals.
    Returns a score [0, 1] based on keyword density across all descriptions.
    """
    if not career_history:
        return 0.0

    all_descriptions = " ".join(
        safe_get(role, "description", default="") for role in career_history
    )

    if not all_descriptions.strip():
        return 0.0

    # Count AI/ML keywords
    ai_hits = count_keyword_matches(all_descriptions, CAREER_AI_KEYWORDS)
    product_hits = count_keyword_matches(all_descriptions, CAREER_PRODUCT_KEYWORDS)
    non_tech_hits = count_keyword_matches(all_descriptions, CAREER_NON_TECH_KEYWORDS)

    # Weighted combination
    positive_signal = (ai_hits * 2.0 + product_hits * 1.0) / max(len(career_history), 1)
    negative_signal = non_tech_hits / max(len(career_history), 1)

    # Normalize to [0, 1]
    # Typical good candidate: 5-15 AI keyword hits → score ~0.7-1.0
    # Typical non-tech: 0 AI hits, 5+ non-tech hits → score ~0.0-0.1
    raw_score = (positive_signal - negative_signal * 0.5) / 10.0
    return clamp(raw_score, 0.0, 1.0)


def _title_chaser_penalty(career_history):
    """
    Detect title-chasing pattern: many short stints with always-increasing titles.
    JD explicitly says: "we're not a fit" for title-chasers.
    Returns a penalty [0, 0.2] to subtract.
    """
    if not career_history or len(career_history) < 3:
        return 0.0

    short_stints = sum(
        1 for role in career_history
        if safe_get(role, "duration_months", default=0) < 18
        and not safe_get(role, "is_current", default=False)
    )

    # If more than half of non-current roles are short stints
    non_current = [r for r in career_history if not safe_get(r, "is_current", default=False)]
    if non_current and short_stints / max(len(non_current), 1) > 0.5:
        return 0.15

    return 0.0


def _services_career_penalty(career_history):
    """
    Detect career spent entirely at services/consulting companies.
    JD: "People who have only worked at consulting firms in their entire career"
    Returns a penalty [0, 0.25] to subtract.
    """
    if not career_history:
        return 0.0

    services_count = 0
    product_count = 0
    for role in career_history:
        _, ctype = _company_type_score(safe_get(role, "company", default=""))
        if ctype == "services":
            services_count += 1
        elif ctype == "product":
            product_count += 1

    total = len(career_history)
    if total > 0 and services_count == total:
        # ALL career at services → heavy penalty
        return 0.25
    elif total > 0 and services_count >= total * 0.75 and product_count == 0:
        # Mostly services, no product experience → moderate penalty
        return 0.15
    elif services_count > 0 and product_count > 0:
        # Mixed → slight penalty
        return 0.05

    return 0.0


def score_title_career(candidate):
    """
    Compute the title & career relevance score for a candidate.
    Returns: (score [0, 1], details dict)
    """
    profile = safe_get(candidate, "profile", default={})
    career_history = safe_get(candidate, "career_history", default=[])

    # 1. Current title score
    current_title = safe_get(profile, "current_title", default="")
    ts = _title_score(current_title)

    # 2. Current company type
    current_company = safe_get(profile, "current_company", default="")
    cs, company_type = _company_type_score(current_company)

    # 3. Career description analysis
    desc_score = _career_description_analysis(career_history)

    # 4. Penalties
    chaser_penalty = _title_chaser_penalty(career_history)
    services_penalty = _services_career_penalty(career_history)

    # Combine: title (40%), description analysis (40%), company type (20%)
    raw_score = (ts * 0.40) + (desc_score * 0.40) + (cs * 0.20)

    # Apply penalties
    final_score = clamp(raw_score - chaser_penalty - services_penalty, 0.0, 1.0)

    details = {
        "title_score": round(ts, 3),
        "company_type": company_type,
        "company_score": round(cs, 3),
        "description_score": round(desc_score, 3),
        "chaser_penalty": round(chaser_penalty, 3),
        "services_penalty": round(services_penalty, 3),
        "final": round(final_score, 3),
    }

    return final_score, details
