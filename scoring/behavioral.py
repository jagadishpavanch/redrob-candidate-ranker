"""
Behavioral Signal Modifier

JD explicitly says: "a perfect-on-paper candidate who hasn't logged in for 6 months
and has a 5% response rate is, for hiring purposes, not actually available."

This component modifies the score based on platform engagement and availability signals.
"""

from config import BEHAVIORAL, REFERENCE_DATE
from utils import safe_get, clamp, days_between


def score_behavioral(candidate):
    """
    Compute behavioral signal modifier.
    Returns: (score [0, 1], details dict)

    This is NOT a simple additive score. It captures:
    1. Availability (active, open to work, notice period)
    2. Engagement quality (response rate, response time)
    3. Platform credibility (verified, completeness)
    4. Market signal (saved by recruiters, search appearances)
    """
    redrob = safe_get(candidate, "redrob_signals", default={})

    score = 0.5  # Start at neutral baseline

    adjustments = {}

    # ---- AVAILABILITY ----

    # Open to work
    open_to_work = safe_get(redrob, "open_to_work_flag", default=False)
    if open_to_work:
        score += 0.08
        adjustments["open_to_work"] = "+0.08"
    else:
        score -= 0.03
        adjustments["not_open_to_work"] = "-0.03"

    # Recency of activity
    last_active = safe_get(redrob, "last_active_date", default="")
    days_since_active = days_between(last_active, REFERENCE_DATE)
    if days_since_active is not None:
        if days_since_active <= BEHAVIORAL["active_days_recent"]:
            score += 0.08
            adjustments["recently_active"] = "+0.08"
        elif days_since_active >= BEHAVIORAL["active_days_stale"]:
            score -= 0.12
            adjustments["stale_profile"] = "-0.12"
        else:
            # Moderate staleness
            score -= 0.04
            adjustments["somewhat_stale"] = "-0.04"

    # Notice period
    notice_days = safe_get(redrob, "notice_period_days", default=60)
    if notice_days <= BEHAVIORAL["notice_period_ideal"]:
        score += 0.06
        adjustments["short_notice"] = "+0.06"
    elif notice_days > BEHAVIORAL["notice_period_long"]:
        score -= 0.06
        adjustments["long_notice"] = "-0.06"

    # ---- ENGAGEMENT QUALITY ----

    # Recruiter response rate
    response_rate = safe_get(redrob, "recruiter_response_rate", default=0.0)
    if response_rate >= BEHAVIORAL["response_rate_great"]:
        score += 0.08
        adjustments["great_response_rate"] = "+0.08"
    elif response_rate >= BEHAVIORAL["response_rate_good"]:
        score += 0.04
        adjustments["good_response_rate"] = "+0.04"
    elif response_rate < 0.1:
        score -= 0.10
        adjustments["poor_response_rate"] = "-0.10"
    elif response_rate < 0.2:
        score -= 0.04
        adjustments["low_response_rate"] = "-0.04"

    # Response time
    response_time = safe_get(redrob, "avg_response_time_hours", default=72)
    if response_time <= BEHAVIORAL["response_time_good"]:
        score += 0.04
        adjustments["fast_responder"] = "+0.04"
    elif response_time >= BEHAVIORAL["response_time_bad"]:
        score -= 0.04
        adjustments["slow_responder"] = "-0.04"

    # Interview completion rate
    interview_rate = safe_get(redrob, "interview_completion_rate", default=0.5)
    if interview_rate >= BEHAVIORAL["interview_completion_good"]:
        score += 0.04
        adjustments["reliable_interviewer"] = "+0.04"
    elif interview_rate < 0.3:
        score -= 0.06
        adjustments["flaky_interviewer"] = "-0.06"

    # Offer acceptance
    offer_rate = safe_get(redrob, "offer_acceptance_rate", default=-1)
    if offer_rate >= 0 and offer_rate < BEHAVIORAL["offer_acceptance_bad"]:
        score -= 0.04
        adjustments["low_offer_acceptance"] = "-0.04"

    # ---- PLATFORM CREDIBILITY ----

    # Profile completeness
    completeness = safe_get(redrob, "profile_completeness_score", default=50)
    if completeness >= BEHAVIORAL["profile_completeness_good"]:
        score += 0.03
        adjustments["complete_profile"] = "+0.03"
    elif completeness < 40:
        score -= 0.04
        adjustments["incomplete_profile"] = "-0.04"

    # Verification
    verified_email = safe_get(redrob, "verified_email", default=False)
    verified_phone = safe_get(redrob, "verified_phone", default=False)
    if verified_email and verified_phone:
        score += 0.03
        adjustments["fully_verified"] = "+0.03"
    elif not verified_email and not verified_phone:
        score -= 0.03
        adjustments["not_verified"] = "-0.03"

    # LinkedIn connected
    linkedin = safe_get(redrob, "linkedin_connected", default=False)
    if linkedin:
        score += 0.02
        adjustments["linkedin_connected"] = "+0.02"

    # ---- MARKET SIGNAL ----

    # GitHub activity (relevant for AI Engineer role)
    github = safe_get(redrob, "github_activity_score", default=-1)
    if github >= BEHAVIORAL["github_active"]:
        score += 0.05
        adjustments["active_github"] = "+0.05"
    elif github >= 0 and github < 10:
        pass  # Neutral — has GitHub but not very active
    # github == -1 → no GitHub linked, not penalized

    # Saved by recruiters (market validation)
    saved = safe_get(redrob, "saved_by_recruiters_30d", default=0)
    if saved >= BEHAVIORAL["saved_by_recruiters_good"]:
        score += 0.04
        adjustments["recruiter_saved"] = "+0.04"

    # ---- SALARY ALIGNMENT ----
    salary = safe_get(redrob, "expected_salary_range_inr_lpa", default={})
    sal_min = safe_get(salary, "min", default=0)
    sal_max = safe_get(salary, "max", default=0)

    if sal_max > 0:
        if sal_max < BEHAVIORAL["salary_range_min_lpa"]:
            # Very low salary expectation — wrong seniority level?
            score -= 0.03
            adjustments["salary_too_low"] = "-0.03"
        elif sal_min > BEHAVIORAL["salary_range_max_lpa"]:
            # Way above budget
            score -= 0.02
            adjustments["salary_too_high"] = "-0.02"

    # ---- WORK MODE ----
    work_mode = safe_get(redrob, "preferred_work_mode", default="")
    if work_mode in ("hybrid", "flexible"):
        score += 0.02
        adjustments["work_mode_match"] = "+0.02"
    elif work_mode == "remote":
        willing = safe_get(redrob, "willing_to_relocate", default=False)
        if not willing:
            score -= 0.03
            adjustments["remote_only"] = "-0.03"

    final = clamp(score, 0.0, 1.0)

    details = {
        "adjustments": adjustments,
        "final": round(final, 3),
    }

    return final, details
