#!/usr/bin/env python3
"""
Intelligent Candidate Discovery & Ranking System
=================================================

Main entry point. Produces a CSV ranking the top 100 candidates from a JSONL pool
for the Senior AI Engineer job description at Redrob AI.

Usage:
    python rank.py --candidates ./candidates.jsonl --out ./submission.csv

Architecture:
    Phase 1: Load candidates from JSONL
    Phase 2: Score each candidate across 5 dimensions + behavioral modifier
    Phase 3: Detect and flag honeypot candidates
    Phase 4: Composite scoring, sort, select top 100
    Phase 5: Generate per-candidate reasoning
    Phase 6: Write CSV output

Constraints satisfied:
    - CPU only, no GPU
    - ≤ 5 minutes wall-clock
    - ≤ 16 GB RAM
    - No network calls
    - Pure Python, no external dependencies
"""

import argparse
import csv
import json
import sys
import time
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from config import WEIGHTS, HONEYPOT
from scoring.title_career import score_title_career
from scoring.skills import score_skills
from scoring.experience import score_experience
from scoring.location import score_location
from scoring.education import score_education
from scoring.behavioral import score_behavioral
from detection.honeypot import compute_honeypot_risk
from reasoning.generator import generate_reasoning


def load_candidates(filepath):
    """Load candidates from JSONL file."""
    candidates = []
    path = Path(filepath)

    if not path.exists():
        print(f"Error: File not found: {filepath}")
        sys.exit(1)

    print(f"Loading candidates from {filepath}...")
    with open(path, "r", encoding="utf-8") as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                candidate = json.loads(line)
                candidates.append(candidate)
            except json.JSONDecodeError as e:
                print(f"Warning: Skipping malformed JSON on line {line_num}: {e}")

    # Also support plain JSON array (for sample_candidates.json)
    if not candidates and path.suffix == ".json":
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, list):
                candidates = data

    print(f"Loaded {len(candidates)} candidates.")
    return candidates


def score_candidate(candidate):
    """
    Score a single candidate across all dimensions.
    Returns: (composite_score, honeypot_risk, score_details)
    """
    # Score each component
    title_score, title_details = score_title_career(candidate)
    skills_score, skills_details = score_skills(candidate)
    exp_score, exp_details = score_experience(candidate)
    loc_score, loc_details = score_location(candidate)
    edu_score, edu_details = score_education(candidate)
    behav_score, behav_details = score_behavioral(candidate)

    # Honeypot detection
    honeypot_risk, honeypot_details = compute_honeypot_risk(candidate)

    # Composite score (weighted sum)
    composite = (
        WEIGHTS["title_career"] * title_score +
        WEIGHTS["skills"] * skills_score +
        WEIGHTS["experience"] * exp_score +
        WEIGHTS["location"] * loc_score +
        WEIGHTS["education"] * edu_score +
        WEIGHTS["behavioral"] * behav_score
    )

    # Apply honeypot penalty (multiplicative)
    if honeypot_risk > 0:
        composite *= (1.0 - honeypot_risk)

    score_details = {
        "title_career": title_details,
        "skills": skills_details,
        "experience": exp_details,
        "location": loc_details,
        "education": edu_details,
        "behavioral": behav_details,
        "honeypot": honeypot_details,
        "component_scores": {
            "title_career": round(title_score, 4),
            "skills": round(skills_score, 4),
            "experience": round(exp_score, 4),
            "location": round(loc_score, 4),
            "education": round(edu_score, 4),
            "behavioral": round(behav_score, 4),
        },
        "composite": round(composite, 4),
    }

    return composite, honeypot_risk, score_details


def rank_candidates(candidates):
    """
    Score all candidates and return sorted results.
    """
    print("Scoring candidates...")
    scored = []

    total = len(candidates)
    milestone = max(total // 10, 1)

    for i, candidate in enumerate(candidates):
        cid = candidate.get("candidate_id", f"UNKNOWN_{i}")
        composite, honeypot_risk, details = score_candidate(candidate)

        scored.append({
            "candidate_id": cid,
            "composite": composite,
            "honeypot_risk": honeypot_risk,
            "honeypot_flagged": honeypot_risk >= HONEYPOT["risk_score_exclusion"],
            "details": details,
            "candidate": candidate,
        })

        if (i + 1) % milestone == 0:
            pct = (i + 1) / total * 100
            print(f"  Progress: {i + 1}/{total} ({pct:.0f}%)")

    print(f"Scored {len(scored)} candidates.")

    # Sort by composite score (descending)
    # Tiebreak: candidate_id ascending (per validation rules)
    scored.sort(key=lambda x: (-x["composite"], x["candidate_id"]))

    return scored


def select_top_100(scored_candidates):
    """
    Select top 100 candidates, excluding honeypots.
    """
    top_100 = []
    honeypots_excluded = 0

    for entry in scored_candidates:
        if len(top_100) >= 100:
            break

        if entry["honeypot_flagged"]:
            honeypots_excluded += 1
            continue

        top_100.append(entry)

    print(f"Selected top 100 (excluded {honeypots_excluded} honeypot candidates).")

    # Verify we have exactly 100
    if len(top_100) < 100:
        print(f"Warning: Only {len(top_100)} non-honeypot candidates available.")
        # Fill remaining from flagged candidates (least risky first)
        flagged = [e for e in scored_candidates if e["honeypot_flagged"]]
        flagged.sort(key=lambda x: x["honeypot_risk"])
        for entry in flagged:
            if len(top_100) >= 100:
                break
            top_100.append(entry)

    return top_100


def write_submission(top_100, output_path):
    """
    Write the submission CSV.
    """
    print(f"Generating reasoning and writing to {output_path}...")

    rows = []
    for rank, entry in enumerate(top_100, 1):
        cid = entry["candidate_id"]
        score = entry["composite"]
        candidate = entry["candidate"]
        details = entry["details"]

        # Generate specific reasoning
        reasoning = generate_reasoning(candidate, rank, score, details)

        rows.append({
            "candidate_id": cid,
            "rank": rank,
            "score": round(score, 4),
            "raw_score": score,
            "reasoning": reasoning,
        })

    # Fix tiebreaks: when rounded scores are equal, the validator requires
    # candidate_id ascending. Our sort already puts lower candidate_id first
    # for equal raw scores, but rounding can create ties from non-equal raws.
    # Solution: ensure strictly non-increasing displayed scores by nudging
    # tied scores so higher-rank always has >= displayed score.
    for i in range(len(rows) - 1):
        if rows[i]["score"] == rows[i + 1]["score"]:
            if rows[i]["candidate_id"] > rows[i + 1]["candidate_id"]:
                # Tiebreak violation: swap would break rank order,
                # so give current rank a tiny bump
                rows[i]["score"] = round(rows[i]["score"] + 0.0001, 4)

    # Final pass: ensure strictly non-increasing scores
    for i in range(len(rows) - 1):
        if rows[i]["score"] < rows[i + 1]["score"]:
            rows[i]["score"] = rows[i + 1]["score"]

    # Remove raw_score before writing
    for row in rows:
        del row["raw_score"]

    # Write CSV
    with open(output_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["candidate_id", "rank", "score", "reasoning"])
        writer.writeheader()
        writer.writerows(rows)

    print(f"Submission written: {output_path}")
    print(f"  Rows: {len(rows)}")
    print(f"  Top candidate: {rows[0]['candidate_id']} (score: {rows[0]['score']})")
    print(f"  Bottom candidate: {rows[-1]['candidate_id']} (score: {rows[-1]['score']})")

    return rows


def print_summary(top_100):
    """Print summary statistics."""
    scores = [e["composite"] for e in top_100]

    print("\n" + "=" * 60)
    print("RANKING SUMMARY")
    print("=" * 60)
    print(f"  Score range: {min(scores):.4f} — {max(scores):.4f}")
    print(f"  Mean score:  {sum(scores) / len(scores):.4f}")

    # Title distribution in top 10
    print("\n  Top 10 candidates:")
    for i, entry in enumerate(top_100[:10], 1):
        c = entry["candidate"]
        title = c.get("profile", {}).get("current_title", "?")
        years = c.get("profile", {}).get("years_of_experience", 0)
        company = c.get("profile", {}).get("current_company", "?")
        print(f"    {i:2d}. [{entry['candidate_id']}] {title} @ {company} ({years:.1f}y) — {entry['composite']:.4f}")

    # Check for honeypots in top 100
    honeypot_count = sum(1 for e in top_100 if e["honeypot_risk"] > 0.3)
    print(f"\n  Candidates with elevated honeypot risk (>0.3): {honeypot_count}")
    print("=" * 60)


def main():
    parser = argparse.ArgumentParser(
        description="Intelligent Candidate Ranking System for Redrob AI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Example:
    python rank.py --candidates ./candidates.jsonl --out ./submission.csv
    python rank.py --candidates ./sample_candidates.json --out ./test_submission.csv
        """,
    )
    parser.add_argument(
        "--candidates",
        required=True,
        help="Path to candidates.jsonl (or .json for sample)",
    )
    parser.add_argument(
        "--out",
        required=True,
        help="Path to write submission CSV",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Print detailed scoring for top candidates",
    )

    args = parser.parse_args()

    start_time = time.time()

    # Phase 1: Load
    candidates = load_candidates(args.candidates)

    if not candidates:
        print("Error: No candidates loaded.")
        sys.exit(1)

    # Phase 2-3: Score all candidates
    scored = rank_candidates(candidates)

    # Phase 4: Select top 100
    top_100 = select_top_100(scored)

    # Phase 5-6: Generate reasoning and write CSV
    rows = write_submission(top_100, args.out)

    # Summary
    print_summary(top_100)

    elapsed = time.time() - start_time
    print(f"\nTotal time: {elapsed:.1f} seconds")

    if elapsed > 300:
        print("WARNING: Exceeded 5-minute budget!")
    else:
        print(f"Time budget remaining: {300 - elapsed:.1f} seconds")

    # Verbose output for debugging
    if args.verbose and top_100:
        print("\n\nDETAILED SCORING (Top 5):")
        for entry in top_100[:5]:
            cid = entry["candidate_id"]
            print(f"\n--- {cid} ---")
            for component, detail in entry["details"].items():
                if component != "candidate":
                    print(f"  {component}: {detail}")


if __name__ == "__main__":
    main()
