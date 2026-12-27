import re
from typing import Optional
from .models import Job


# ---------- job_type ----------

_INTERNSHIP_RE = re.compile(r"\b(internship|interns?|co.op|coop)\b", re.IGNORECASE)


def classify_job_type(title: str, description_raw: str) -> str:
    text = f"{title} {description_raw}"
    if _INTERNSHIP_RE.search(text):
        return "internship"
    return "full_time"


# ---------- seniority ----------

_SENIOR_RE = re.compile(r"\b(senior|staff|principal|lead|manager)\b", re.IGNORECASE)
_ENTRY_RE = re.compile(r"\b(junior|entry|associate|assistant|fresher|graduate|new.?grad)\b", re.IGNORECASE)


def classify_seniority(title: str, description_raw: str) -> str:
    text = f"{title} {description_raw}"
    if _INTERNSHIP_RE.search(text):
        return "intern"
    if _ENTRY_RE.search(text):
        return "entry"
    if _SENIOR_RE.search(text):
        return "senior"
    return "mid"


# ---------- eligibility ----------

INDIA_OK_LOCATION_HINTS = [
    "india", "indian", "bangalore", "bengaluru", "mumbai", "delhi",
    "hyderabad", "pune", "chennai", "kolkata", "worldwide", "global",
]
RESTRICTED_LOCATION_HINTS = [
    "us only", "usa only", "united states only", "us citizens",
    "remote - us", "remote-us", "us-based", "us based",
    "united states", "usa",
]


def classify_eligibility(title: str, location: Optional[str], description_raw: str) -> str:
    loc = (location or "").lower()
    text = f"{title} {description_raw} {loc}".lower()

    # Explicit India signals
    if any(hint in loc for hint in INDIA_OK_LOCATION_HINTS):
        if "us" in loc and ("remote - us" in loc or "us-only" in loc or "us only" in loc):
            return "restricted"
        return "india_ok"

    # "Remote" alone -> unknown (not india_ok, not restricted)
    if loc.strip() == "remote":
        return "unknown"

    # Restricted signals (check location first)
    if any(hint in loc for hint in RESTRICTED_LOCATION_HINTS):
        return "restricted"
    if "united states" in text or re.search(r"\bus\b", loc):
        return "restricted"

    # Worldwide / global without US restriction -> india_ok
    if "worldwide" in loc or "global" in loc:
        return "india_ok"

    return "unknown"


# ---------- min_experience ----------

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
    job.job_type = classify_job_type(job.title, job.description_raw)
    job.seniority = classify_seniority(job.title, job.description_raw)
    job.eligibility = classify_eligibility(job.title, job.location, job.description_raw)
    job.min_experience = classify_min_experience(job.description_raw)
    return job
