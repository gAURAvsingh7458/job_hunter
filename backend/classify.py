import re
from typing import Optional
from .models import Job


# ---------- job_type (title only) ----------

_INTERNSHIP_RE = re.compile(r"\b(internship|interns?|co.op|coop)\b", re.IGNORECASE)


def classify_job_type(title: str, description_raw: str = "") -> str:
    """Decide job_type from the title only — never from description words."""
    if _INTERNSHIP_RE.search(title or ""):
        return "internship"
    return "full_time"


# ---------- seniority (title only) ----------

_SENIOR_RE = re.compile(r"\b(senior|staff|principal|lead|manager)\b", re.IGNORECASE)
_ENTRY_RE = re.compile(
    r"\b(junior|entry|associate|assistant|fresher|graduate|new.?grad)\b", re.IGNORECASE
)


def classify_seniority(title: str, description_raw: str = "") -> str:
    """Decide seniority from the title only. Senior keywords win over entry words."""
    title_text = title or ""
    if _INTERNSHIP_RE.search(title_text):
        return "intern"
    if _SENIOR_RE.search(title_text):
        return "senior"
    if _ENTRY_RE.search(title_text):
        return "entry"
    return "mid"


# ---------- eligibility ----------

# Whole-word matchers so "Indiana" is NOT matched as "india"
_INDIA_WORDS_RE = re.compile(
    r"\b(india|indian|bangalore|bengaluru|mumbai|delhi|hyderabad|pune|chennai|kolkata)\b",
    re.IGNORECASE,
)
_GLOBAL_WORDS_RE = re.compile(r"\b(worldwide|global|anywhere)\b", re.IGNORECASE)


def classify_eligibility(
    title: str, location: Optional[str], description_raw: str = ""
) -> str:
    """Decide eligibility from location only.

    - India whole words / Worldwide / Global / Anywhere -> india_ok
    - Plain "Remote" -> unknown
    - Any specific non-India city/country -> restricted
    - Empty -> unknown
    """
    loc = (location or "").strip()

    if not loc:
        return "unknown"

    # Plain Remote stays unknown
    if loc.lower() == "remote":
        return "unknown"

    # India whole words -> india_ok (so "Indiana" is not India)
    if _INDIA_WORDS_RE.search(loc):
        return "india_ok"

    # Global-ish words -> india_ok
    if _GLOBAL_WORDS_RE.search(loc):
        return "india_ok"

    # Anything else specific -> restricted
    return "restricted"


# ---------- min_experience (description only) ----------

_YEARS_RE = re.compile(r"(\d+)\s*\+?\s*years?\b", re.IGNORECASE)


def classify_min_experience(description_raw: str) -> Optional[int]:
    text = description_raw or ""
    match = _YEARS_RE.search(text)
    if match:
        return int(match.group(1))
    return None


# ---------- full classification ----------

def classify_job(job: Job) -> Job:
    """Set job_type, seniority, eligibility, min_experience on the job object."""
    job.job_type = classify_job_type(job.title)
    job.seniority = classify_seniority(job.title)
    job.eligibility = classify_eligibility(job.title, job.location)
    job.min_experience = classify_min_experience(job.description_raw)
    return job
