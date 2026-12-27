from typing import List, Tuple
from .models import Job, Profile


def _tokenize(text: str) -> List[str]:
    return [t.strip().lower() for t in text.replace(",", " ").split() if t.strip()]


def compute_match(job: Job, profile: Profile) -> Tuple[int, List[str]]:
    """
    Deterministic match scoring for Sprint 0.
    Returns (score 0-100, explanation strings).
    """
    score = 0
    reasons: List[str] = []

    job_text = f"{job.title} {job.description_clean} {job.company}".lower()
    job_tokens = set(_tokenize(job_text))

    # --- Skill overlap ---
    matched_skills = []
    for skill in profile.skills:
        if skill.lower() in job_text:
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

    # --- Role fit ---
    role_hits = 0
    for role in profile.target_roles:
        if role.lower() in job_text:
            role_hits += 1
    if role_hits:
        score += min(role_hits * 10, 20)
        reasons.append(f"Target role matched: {', '.join(profile.target_roles[:3])}")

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

    # Cap at 100
    score = min(score, 100)

    return score, reasons


def match_jobs(jobs: List[Job], profile: Profile) -> List[Job]:
    for job in jobs:
        score, reasons = compute_match(job, profile)
        job.match_score = score
        job.match_explanation = reasons
    jobs.sort(key=lambda j: (j.match_score or 0), reverse=True)
    return jobs
