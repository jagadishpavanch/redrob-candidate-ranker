"""
Shared utilities for the ranking system.
"""

from datetime import datetime, date


def parse_date(date_str):
    """Parse a date string (YYYY-MM-DD) to a date object. Returns None on failure."""
    if not date_str:
        return None
    try:
        return datetime.strptime(date_str, "%Y-%m-%d").date()
    except (ValueError, TypeError):
        return None


def days_between(date_str_1, date_str_2):
    """
    Compute days between two date strings.
    Returns None if either date is invalid.
    """
    d1 = parse_date(date_str_1)
    d2 = parse_date(date_str_2)
    if d1 is None or d2 is None:
        return None
    return abs((d2 - d1).days)


def normalize_text(text):
    """Lowercase and strip a string for matching."""
    if not text:
        return ""
    return text.strip().lower()


def safe_get(d, *keys, default=None):
    """Safely traverse nested dicts."""
    current = d
    for key in keys:
        if isinstance(current, dict):
            current = current.get(key, default)
        else:
            return default
    return current


def clamp(value, min_val, max_val):
    """Clamp a value between min and max."""
    return max(min_val, min(max_val, value))


def count_keyword_matches(text, keywords):
    """Count how many keywords appear in text (case-insensitive)."""
    if not text:
        return 0
    text_lower = text.lower()
    return sum(1 for kw in keywords if kw.lower() in text_lower)
