# Intelligent Candidate Discovery & Ranking System

A high-performance, deterministic candidate ranking system built for the **Redrob Intelligent Candidate Discovery & Ranking Challenge**. 

This system is designed to identify the top 100 candidates from a pool of 100,000 for a **Senior AI Engineer - Founding Team** role, adhering to strict CPU-only compute constraints, platform behavioral dynamics, and honeypot detection heuristics.

---

## 🚀 Key Highlights & Performance

- **Execution Time:** ~95 seconds on 100K candidates (well under the 5-minute wall-clock limit).
- **Resource Usage:** ~600 MB RAM (well under the 16 GB limit).
- **Compute Environment:** CPU-only, offline, standard Python standard library only (no third-party dependencies required).
- **Honeypot Rate:** **0%** honeypot presence in the top 100 (achieved via robust multi-factor heuristic checks).
- **Compliance:** 100% compliant with all validation formats and requirements.

---

## 🛠️ Architecture & Core Components

Rather than relying on resource-intensive, non-deterministic embedding-based models or black-box LLMs, this system utilizes a **multi-dimensional rule-based scoring and filtering pipeline**.

### 1. Hard filters & Honeypot Detection
The pipeline begins by analyzing all candidates for anomaly patterns indicating "honeypot" or fabricated profiles:
- **Tenure Mismatch:** Flagging profiles claiming $X$ years of experience where the sum of actual durations in career history is far less.
- **Impossible Skill Claims:** Catching profiles claiming "expert" status in multiple fields with zero endorsements and zero months of usage.
- **Inconsistencies:** High AI skill counts on profiles with non-tech titles (e.g., Marketing Managers or HR Representatives).

### 2. Multi-Dimensional Scoring (Weight: 0.85)
Candidates are scored across five key dimensions derived directly from the job description:
1. **Title & Career Relevance (30%):** A three-tier classification of titles (AI/ML core vs Adjacent Tech vs Non-tech) and semantic analysis of job descriptions. Includes penalties for service/consulting companies (as specified in the JD) and title-chasing patterns.
2. **Skills Match with Trust (25%):** Skills are categorized into Tier A (direct match), Tier B (supporting ML), and Tier C (general tech). A **Trust Multiplier** scales down skills that lack endorsements or duration.
3. **Experience Fit (15%):** Scores candidate seniority against the ideal 5-9 years band, with an added bonus for recent AI/ML work.
4. **Location Fit (10%):** Prioritizes candidates located in Pune/Noida (preferred) and other key tech hubs in India.
5. **Education (5%):** Evaluates STEM/CS degrees, institution tier, and relevant AI/ML certifications.

### 3. Behavioral Signal Modifier (Weight: 0.15)
To prioritize candidates who are actually available and responsive, we evaluate platform interaction signals:
- **Availability:** Boosts for `open_to_work_flag`, short notice periods, and recent activity. Penalizes stale accounts.
- **Engagement Quality:** Evaluates recruiter response rate, response time, and interview completion rates.
- **Verification:** Credibility checks for verified email/phone and linked social accounts.

---

## 📁 Repository Structure

```
.
├── rank.py                  # Main CLI entry point
├── config.py                # All weights, taxonomies, and thresholds
├── utils.py                 # Common utility functions
├── scoring/
│   ├── title_career.py      # Component 1: Title & Career Relevance
│   ├── skills.py            # Component 2: Skills Match with Trust
│   ├── experience.py        # Component 3: Experience Fit
│   ├── location.py          # Component 4: Location Fit
│   ├── education.py         # Component 5: Education
│   └── behavioral.py        # Behavioral Signal Modifier
├── detection/
│   └── honeypot.py          # Heuristics for honeypot detection
├── reasoning/
│   └── generator.py         # Custom reasoning generator (specific, fact-based)
└── .gitignore               # Configured to ignore huge datasets and caches
```

---

## 💻 How to Run

### Setup
No external installation is required! The system runs on pure Python 3.10+.

```bash
# Clone the repository
git clone <your-repo-url>
cd redrob-candidate-ranker
```

### Rank Candidates
Execute the main script by pointing to the candidates file and output destination:

```bash
# To run on the full candidates.jsonl file
python rank.py --candidates /path/to/candidates.jsonl --out ./submission.csv

# To run on a sample file with verbose log outputs
python rank.py --candidates ./[PUB] India_runs_data_and_ai_challenge/India_runs_data_and_ai_challenge/sample_candidates.json --out ./test_submission.csv --verbose
```

### Validate Output
You can validate the generated output using the challenge's official validator:

```bash
python ./[PUB] India_runs_data_and_ai_challenge/India_runs_data_and_ai_challenge/validate_submission.py ./submission.csv
```
