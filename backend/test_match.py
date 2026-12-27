import pytest
from backend.models import Job, Profile
from backend.match import compute_match


def make_job(
    title: str,
    description_raw: str,
    description_clean: str = "",
    company: str = "Acme",
    **kwargs,
) -> Job:
    data = {
        "source": "test",
        "source_id": "test-1",
        "title": title,
        "company": company,
        "location": "Remote",
        "remote": True,
        "salary_min": 100000,
        "salary_max": 150000,
        "url": "https://example.com/job/1",
        "description_raw": description_raw,
        "description_clean": description_clean,
    }
    data.update(kwargs)
    return Job(**data)


def make_profile(
    skills=None,
    target_roles=None,
    years_experience: int = 0,
    remote_preferred: bool = True,
    salary_min: int | None = None,
    **kwargs,
) -> Profile:
    data = {
        "full_name": "Test User",
        "email": "test@test.com",
        "skills": skills or [],
        "target_roles": target_roles or [],
        "years_experience": years_experience,
        "remote_preferred": remote_preferred,
        "salary_min": salary_min,
    }
    data.update(kwargs)
    return Profile(**data)


def test_skill_r_does_not_match_backend_engineer():
    """The single letter "r" must not match as a substring inside "engineer"."""
    job = make_job("Backend Engineer", "We need a backend engineer.")
    profile = make_profile(skills=["r"])
    score, reasons = compute_match(job, profile)
    assert not any("Skills match" in r for r in reasons)


def test_skill_cpp_matches():
    job = make_job("C++ Developer", "We write c++ code.")
    profile = make_profile(skills=["c++"])
    score, reasons = compute_match(job, profile)
    assert any("Skills match" in r and "c++" in r for r in reasons)


def test_skill_csharp_matches():
    job = make_job("C# Developer", "We write c# code.")
    profile = make_profile(skills=["c#"])
    score, reasons = compute_match(job, profile)
    assert any("Skills match" in r and "c#" in r for r in reasons)


def test_skill_nodejs_matches():
    job = make_job("Node.js Developer", "We use node.js.")
    profile = make_profile(skills=["node.js"])
    score, reasons = compute_match(job, profile)
    assert any("Skills match" in r and "node.js" in r for r in reasons)


def test_java_does_not_match_javascript():
    job = make_job("JavaScript Developer", "We write javascript code.")
    profile = make_profile(skills=["java"])
    score, reasons = compute_match(job, profile)
    assert not any("Skills match" in r and "java" in r for r in reasons)


def test_fresher_lower_score_senior_than_intern():
    """A fresher (0 years) gets a lower score for a senior title than an intern title."""
    desc = "We are building AI systems with python and ml."
    senior_job = make_job("Senior AI Engineer", desc)
    intern_job = make_job("AI Engineer Intern", desc)
    profile = make_profile(
        years_experience=0, skills=["python"], target_roles=["ai engineer"]
    )

    senior_score, _ = compute_match(senior_job, profile)
    intern_score, _ = compute_match(intern_job, profile)

    assert senior_score < intern_score


def test_role_reason_lists_only_matched_roles():
    job = make_job("Backend Engineer", "Python and postgresql required.")
    profile = make_profile(
        skills=["python"], target_roles=["backend engineer", "devops engineer"]
    )
    score, reasons = compute_match(job, profile)
    role_reasons = [r for r in reasons if r.startswith("Target role matched")]
    assert len(role_reasons) == 1
    assert "backend engineer" in role_reasons[0]
    assert "devops engineer" not in role_reasons[0]


def test_experience_penalty_subtracts_thirty():
    job = make_job("Backend Engineer", "Requires 5+ years of python experience.")
    profile = make_profile(years_experience=2, skills=["python"])
    score, reasons = compute_match(job, profile)
    assert any("Needs 5+ years" in r for r in reasons)
    # Skill match gives 15, penalty gives -30 -> -15 -> clamped to 0
    assert score == 0


def test_only_one_experience_penalty_applied():
    """If both the years requirement and senior title apply, only one -30 penalty."""
    job = make_job(
        "Senior Backend Engineer", "Requires 5+ years of python experience."
    )
    profile = make_profile(years_experience=2, skills=["python"])
    score, reasons = compute_match(job, profile)
    # Skill match: 15. Only one -30 penalty. 15 - 30 = -15 -> clamped to 0.
    assert score == 0
    # Only one experience-related penalty reason should appear
    exp_reasons = [r for r in reasons if "Needs" in r or "Senior-level" in r]
    assert len(exp_reasons) == 1


def test_score_clamped_at_zero():
    job = make_job("Senior DevOps", "Requires 10+ years of kubernetes.")
    profile = make_profile(years_experience=0, skills=["kubernetes"])
    score, reasons = compute_match(job, profile)
    assert score == 0


def test_score_clamped_at_100():
    job = make_job(
        "Backend Engineer",
        "Python and fastapi required. Remote. 2+ years.",
    )
    profile = make_profile(
        years_experience=5,
        skills=["python", "fastapi", "postgresql", "docker", "aws"],
        target_roles=["backend engineer"],
        remote_preferred=True,
        salary_min=100000,
    )
    score, reasons = compute_match(job, profile)
    assert score <= 100
