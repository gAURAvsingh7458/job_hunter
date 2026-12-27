import re
from typing import List, Tuple
from .models import Job, Profile


def _whole_word_search(term: str, text: str) -> bool:
    r"""Return True if term appears as a whole term in text (case-insensitive).

    Boundaries (?<![\w+#]) and (?![\w+#]) prevent substring matches so that,
    for example, "r" does not match inside "engineer" and "java" does not
    match inside "javascript", while "c++", "c#" and "node.js" still match.
    """
    pattern = re.compile(
        r"(?<![\w+#])" + re.escape(term) + r"(?![\w+#])",
        re.IGNORECASE,
    )
    return pattern.search(text) is not None


def compute_match(job: Job, profile: Profile) -> Tuple[int, List[str]]:
    r"""
    Deterministic match scoring for Sprint 0.
    Returns (score 0-100, explanation strings).
    """
    score = 0
    reasons: List[str] = []

    # Search text: title + raw + clean description (company excluded)
    search_text = f"{job.title} {job.description_raw} {job.description_clean}"

    # --- Skill overlap (whole-term matching) ---
    matched_skills = []
    for skill in profile.skills:
        if _whole_word_search(skill, search_text):
            matched_skills.append(skill)

    if matched_skills:
        skill_score = min(len(matched_skills) * 15, 45)
        score += skill_score
        reasons.append(
            f"Skills match: {', '.join(matched_skills[:4])}"
            + (f" (+{len(matched_skills)-4} more)" if len(matched_skills) > 4 else "")
        )
    else:
        reasons.append("No direct skill keywords found in JD")

    # --- Role fit (whole-term matching, list only matched roles) ---
    matched_roles = []
    for role in profile.target_roles:
        if _whole_word_search(role, search_text):
            matched_roles.append(role)

    if matched_roles:
        score += min(len(matched_roles) * 10, 20)
        reasons.append(f"Target role matched: {', '.join(matched_roles[:3])}")

    # --- Location / remote ---
    if profile.remote_preferred and job.remote:
        score += 15
        reasons.append("Remote-friendly")
    elif profile.location and job.location and profile.location.lower() in job.location.lower():
        score += 10
        reasons.append(f"Location match: {job.location}")

    # --- Salary sanity ---
    if profile.salary_min and job.salary_min and job.salary_min >= profile.salary_min:
        score += 10
        reasons.append("Salary meets minimum")
    elif profile.salary_min and job.salary_min:
        reasons.append("Salary below your minimum")

    # --- Experience requirements (penalties 3 and 4: apply only one) ---
    experience_penalty_applied = False

    # Penalty 3: years requirement read from description_raw
    years_match = re.search(r"(\d+)\s*\+?\s*years?\b", job.description_raw, re.IGNORECASE)
    if years_match:
        required_years = int(years_match.group(1))
        if required_years > profile.years_experience + 1:
            score -= 30
            reasons.append(f"Needs {required_years}+ years")
            experience_penalty_applied = True

    # Penalty 4: senior-level title with low experience
    if not experience_penalty_applied and profile.years_experience < 3:
        senior_keywords = ["senior", "lead", "staff", "principal"]
        title_lower = job.title.lower()
        for kw in senior_keywords:
            if kw in title_lower:
                score -= 30
                reasons.append(f"Senior-level role ({kw}) with limited experience")
                experience_penalty_applied = True
                break

    # Clamp score between 0 and 100
    score = max(0, min(score, 100))

    return score, reasons


def match_jobs(jobs: List[Job], profile: Profile) -> List[Job]:
    for job in jobs:
        score, reasons = compute_match(job, profile)
        job.match_score = score
        job.match_explanation = reasons
    jobs.sort(key=lambda j: (j.match_score or 0), reverse=True)
    return jobs
