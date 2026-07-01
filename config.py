"""
Configuration: All weights, thresholds, skill taxonomies, and constants.
Single source of truth for the ranking system.
"""

# ==============================================================================
# Component Weights (must sum to 1.0)
# ==============================================================================
WEIGHTS = {
    "title_career": 0.30,
    "skills": 0.25,
    "experience": 0.15,
    "location": 0.10,
    "education": 0.05,
    "behavioral": 0.15,
}

# ==============================================================================
# Scoring Formula (submission_spec Section 4)
# ==============================================================================
COMPOSITE_FORMULA = {
    "NDCG@10": 0.50,
    "NDCG@50": 0.30,
    "MAP": 0.15,
    "P@10": 0.05,
}

# ==============================================================================
# Experience Range (from JD: "5-9 years")
# ==============================================================================
EXPERIENCE_RANGES = [
    # (min_years, max_years, score)
    (5, 9, 1.0),
    (4, 5, 0.85),
    (9, 12, 0.80),
    (3, 4, 0.65),
    (12, 15, 0.60),
    (2, 3, 0.45),
    (15, 20, 0.40),
    (0, 2, 0.20),
    (20, 50, 0.25),
]

# ==============================================================================
# Title Relevance Tiers
# ==============================================================================
# Direct AI/ML titles — these people do AI/ML as their primary job
TITLE_TIER_1 = [
    "ai engineer", "ml engineer", "machine learning engineer",
    "data scientist", "deep learning engineer", "nlp engineer",
    "research engineer", "applied scientist", "mlops engineer",
    "ai researcher", "ml researcher", "computer vision engineer",
    "ranking engineer", "search engineer", "recommendation engineer",
    "recommendation systems engineer", "recommendations engineer",
    "senior ai engineer", "senior ml engineer", "senior machine learning",
    "lead ai engineer", "lead ml engineer", "principal ai engineer",
    "staff ml engineer", "staff ai engineer",
    "junior ml engineer", "junior ai engineer",
    "senior data scientist", "lead data scientist",
    "senior research engineer", "applied ml engineer",
    "senior machine learning engineer",
]

# Adjacent technical roles — might have ML exposure
TITLE_TIER_2 = [
    "software engineer", "backend engineer", "full stack engineer",
    "data engineer", "data analyst", "analytics engineer",
    "platform engineer", "infrastructure engineer",
    "devops engineer", "site reliability engineer",
    "software developer", "senior software engineer",
    "tech lead", "engineering manager", "cto",
    "senior data engineer", "lead engineer",
]

# Non-tech titles — JD explicitly warns these are traps
TITLE_NON_TECH = [
    "marketing manager", "hr manager", "accountant",
    "sales executive", "content writer", "graphic designer",
    "operations manager", "project manager", "business analyst",
    "customer support", "civil engineer", "mechanical engineer",
    "product manager",
]

# ==============================================================================
# Services/Consulting Companies (JD explicitly warns about)
# ==============================================================================
SERVICES_COMPANIES = [
    "tcs", "infosys", "wipro", "accenture", "cognizant", "capgemini",
    "hcl", "tech mahindra", "mindtree", "ltimindtree", "mphasis",
    "persistent", "l&t infotech", "lti", "hexaware", "niit",
    "cyient", "zensar", "birlasoft", "coforge", "sonata software",
    "tata consultancy", "larsen", "deloitte", "pwc", "kpmg", "ey",
    "ernst & young", "mckinsey", "bcg", "bain",
]

# Known product companies (positive signal)
PRODUCT_COMPANIES = [
    "google", "microsoft", "amazon", "meta", "facebook", "apple",
    "netflix", "uber", "airbnb", "stripe", "shopify", "spotify",
    "twitter", "linkedin", "salesforce", "adobe", "oracle",
    "flipkart", "swiggy", "zomato", "razorpay", "phonepe",
    "cred", "meesho", "dream11", "freshworks", "zoho",
    "ola", "paytm", "myntra", "unacademy", "byju", "byjus",
    "groww", "zerodha", "nykaa", "lenskart", "dunzo",
    "atlassian", "databricks", "snowflake", "confluent",
    "elastic", "mongodb", "redis", "cockroach",
    "openai", "anthropic", "cohere", "hugging face", "huggingface",
]

# ==============================================================================
# Skill Taxonomy
# ==============================================================================
# TIER A: Direct match to JD requirements
SKILLS_TIER_A = {
    "embeddings", "sentence-transformers", "sentence transformers",
    "faiss", "pinecone", "weaviate", "qdrant", "milvus",
    "opensearch", "elasticsearch", "elastic search",
    "nlp", "natural language processing", "information retrieval",
    "ranking", "learning to rank", "learning-to-rank", "l2r",
    "recommendation systems", "recommender systems",
    "rag", "retrieval augmented generation", "retrieval-augmented",
    "vector search", "vector-search", "hybrid search", "hybrid-search",
    "ndcg", "mrr", "map", "evaluation frameworks",
    "search relevance", "semantic search", "re-ranking", "reranking",
    "bge", "e5", "colbert", "bm25",
}

# TIER B: Strong supporting signal
SKILLS_TIER_B = {
    "pytorch", "tensorflow", "transformers", "hugging face", "huggingface",
    "fine-tuning", "fine tuning", "finetuning",
    "lora", "qlora", "peft", "llm", "llms", "large language models",
    "deep learning", "deep-learning", "neural networks", "neural-networks",
    "xgboost", "lightgbm", "catboost", "gradient boosting",
    "scikit-learn", "sklearn", "feature engineering", "feature-engineering",
    "mlops", "ml ops", "model deployment", "model serving",
    "bert", "gpt", "t5", "llama", "mistral",
    "langchain", "llamaindex",
    "computer vision", "image classification", "object detection",
    "gans", "generative ai", "generative-ai",
    "reinforcement learning", "rl",
    "statistical modeling", "statistics",
    "bayesian", "time series", "forecasting",
    "a/b testing", "ab testing", "experimentation",
    "bentoml", "mlflow", "weights & biases", "wandb",
    "speech recognition", "tts", "asr",
    "data science", "machine learning",
}

# TIER C: Supporting tech skills
SKILLS_TIER_C = {
    "python", "sql", "docker", "kubernetes", "k8s",
    "aws", "gcp", "azure", "cloud",
    "spark", "pyspark", "airflow", "apache beam",
    "kafka", "data engineering", "data pipelines",
    "ci/cd", "git", "github", "gitlab",
    "linux", "bash", "shell",
    "postgresql", "mysql", "mongodb", "redis",
    "api", "rest", "grpc", "flask", "fastapi", "django",
    "java", "scala", "go", "golang", "rust", "c++",
    "databricks", "snowflake", "dbt",
    "apache flink", "apache beam", "ray",
    "terraform", "ansible",
    "monitoring", "prometheus", "grafana",
    "pandas", "numpy", "scipy", "matplotlib",
}

# TIER D: Irrelevant to role (noise or trap signal)
SKILLS_TIER_D = {
    "photoshop", "illustrator", "figma", "canva",
    "seo", "content writing", "copywriting", "blogging",
    "marketing", "digital marketing", "social media",
    "accounting", "tally", "quickbooks",
    "six sigma", "lean", "supply chain",
    "sap", "erp", "crm", "salesforce admin",
    "powerpoint", "excel", "word",
    "angular", "react", "vue", "svelte",
    "tailwind", "css", "html", "bootstrap",
    "node.js", "nodejs", "express",
    "typescript", "javascript", "jquery",
    "redux", "graphql", "webpack", "vite",
    "swift", "kotlin", "flutter", "react native",
    "solidworks", "autocad", "creo", "ansys",
    "mechanical", "civil", "electrical",
    "hr", "recruitment", "talent acquisition",
    "project management", "pmp", "scrum master",
    "agile", "jira", "confluence",
}

# Skill tier weights
SKILL_TIER_WEIGHTS = {
    "A": 1.0,
    "B": 0.65,
    "C": 0.25,
    "D": 0.0,
}

# ==============================================================================
# Location Scoring
# ==============================================================================
# JD: Pune/Noida preferred, Hyderabad/Mumbai/Delhi NCR welcome
LOCATION_PREFERRED = ["pune", "noida"]
LOCATION_WELCOME = [
    "hyderabad", "mumbai", "delhi", "new delhi", "gurgaon", "gurugram",
    "bangalore", "bengaluru", "chennai", "kolkata",
    "delhi ncr", "ncr", "greater noida", "ghaziabad", "faridabad",
]
LOCATION_INDIA_OTHER = ["india"]  # country = India but not in preferred/welcome

# Location scores
LOCATION_SCORES = {
    "preferred": 1.0,
    "welcome": 0.85,
    "india_other": 0.65,
    "outside_india": 0.30,
}

# ==============================================================================
# Education Field Relevance
# ==============================================================================
EDUCATION_FIELDS_PRIMARY = [
    "computer science", "artificial intelligence", "machine learning",
    "data science", "information technology", "computer engineering",
    "software engineering", "computational linguistics",
    "natural language processing",
]

EDUCATION_FIELDS_ADJACENT = [
    "electrical engineering", "electronics", "mathematics", "statistics",
    "physics", "applied mathematics", "operations research",
    "information systems", "computational science",
    "biomedical engineering", "signal processing",
]

EDUCATION_FIELDS_ENGINEERING = [
    "mechanical engineering", "civil engineering", "chemical engineering",
    "aerospace", "industrial engineering", "environmental engineering",
    "material science", "metallurgy",
]

# Institution tier scores
INSTITUTION_TIER_SCORES = {
    "tier_1": 1.0,
    "tier_2": 0.8,
    "tier_3": 0.5,
    "tier_4": 0.3,
    "unknown": 0.4,
}

# ==============================================================================
# Behavioral Signal Thresholds
# ==============================================================================
BEHAVIORAL = {
    # Positive thresholds
    "response_rate_good": 0.5,
    "response_rate_great": 0.7,
    "active_days_recent": 60,  # days from reference date
    "active_days_stale": 180,
    "notice_period_ideal": 30,
    "notice_period_long": 90,
    "interview_completion_good": 0.7,
    "response_time_good": 48,  # hours
    "response_time_bad": 168,  # hours (1 week)
    "profile_completeness_good": 80,
    "github_active": 40,
    "saved_by_recruiters_good": 5,
    "salary_range_min_lpa": 15,  # Senior AI Engineer expected range
    "salary_range_max_lpa": 70,
    "offer_acceptance_bad": 0.3,
    "connections_good": 100,
}

# Reference date for computing recency (approximate current date)
REFERENCE_DATE = "2026-06-01"

# ==============================================================================
# Honeypot Detection Thresholds
# ==============================================================================
HONEYPOT = {
    "experience_tenure_ratio_threshold": 2.5,  # claimed / actual
    "expert_skills_no_endorsement_threshold": 3,  # count of expert skills with 0 endorsements
    "max_expert_skills_reasonable": 5,  # more than this is suspicious
    "zero_duration_expert_threshold": 2,  # expert skills with 0 duration
    "risk_score_exclusion": 0.65,  # above this → exclude from top-100
}

# ==============================================================================
# Career Description Keywords (for semantic analysis without embeddings)
# ==============================================================================
# Keywords indicating genuine AI/ML production work
CAREER_AI_KEYWORDS = [
    "embedding", "embeddings", "vector", "retrieval", "ranking",
    "recommendation", "search", "nlp", "natural language",
    "machine learning", "deep learning", "neural network",
    "model", "training", "inference", "deployed", "production",
    "pipeline", "feature", "a/b test", "experiment",
    "transformer", "bert", "gpt", "llm",
    "fine-tun", "fine tun",  # catches fine-tuning, fine-tuned
    "pytorch", "tensorflow", "scikit",
    "classification", "regression", "clustering",
    "data scientist", "ml engineer", "ai engineer",
    "evaluation", "metric", "precision", "recall",
    "hugging face", "huggingface",
    "reinforcement learning",
    "computer vision", "object detection", "image",
    "generative", "diffusion",
    "rag", "retrieval-augmented",
]

# Keywords indicating product/engineering work (positive even without AI)
CAREER_PRODUCT_KEYWORDS = [
    "product", "users", "customers", "scale", "shipped",
    "built", "designed", "owned", "led",
    "api", "microservice", "distributed",
    "real-time", "streaming", "batch",
    "monitoring", "observability", "sla",
    "architecture", "system design",
]

# Keywords indicating services/consulting/non-tech
CAREER_NON_TECH_KEYWORDS = [
    "consulting", "advisory", "stakeholder",
    "slide", "presentation", "powerpoint",
    "process re-engineering", "business diagnostic",
    "brand", "branding", "packaging",
    "editorial", "seo", "content",
    "accounting", "audit", "compliance", "gaap", "tax",
    "hr", "talent acquisition", "support agent",
    "cad", "solidworks", "creo", "ansys",
    "manufacturing", "tooling", "warehouses",
    "fulfillment", "logistics", "supply chain",
]
