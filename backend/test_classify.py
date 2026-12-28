from backend.models import Job
from backend.classify import (
    classify_job,
    classify_job_type,
    classify_seniority,
    classify_eligibility,
    classify_min_experience,
)


def _job(title: str, location: str | None = None, description_raw: str = "") -> Job:
    return Job(
        source="test",
        source_id="test-1",
        title=title,
        company="TestCo",
        location=location,
        remote=False,
        url="https://example.com/job/1",
        description_raw=description_raw,
        description_clean=description_raw,
    )


# ---------- Real titles from the database ----------

REAL_TITLES = [
    # (title, location, expected_seniority, expected_job_type, expected_eligibility, description)
    (
        "Senior React Full-stack Developer",
        "USA, Canada, South Africa, Morocco, Europe, APAC, Latin America (LATAM), Western Asia (Middle East)",
        "senior",
        "full_time",
        "restricted",
        "We're placing senior tech professionals in 75+ countries.",
    ),
    (
        "Tech Lead Full-Stack Rails Engineer",
        "USA, Canada, USA timezones",
        "senior",
        "full_time",
        "restricted",
        "5+ years of Ruby on Rails experience required.",
    ),
    (
        "Remote Office Assistant",
        "Worldwide",
        "entry",
        "full_time",
        "india_ok",
        "Office assistant role, remote worldwide.",
    ),
    (
        "Customer Service Representative",
        "USA",
        "mid",
        "full_time",
        "restricted",
        "Customer support role based in the USA.",
    ),
    (
        "Finance & Strategy Intern",
        "San Francisco, New York",
        "intern",
        "internship",
        "restricted",
        "Summer internship for finance students.",
    ),
    (
        "High School Internship, Software Engineering (Summer 2027)",
        "Seattle, San Francisco",
        "intern",
        "internship",
        "restricted",
        "High school internship program.",
    ),
    (
        "Staff Backend Engineer, Supportability Decisions",
        "Dublin",
        "senior",
        "full_time",
        "restricted",
        "Staff-level backend engineer role.",
    ),
    (
        "Engineering Manager, Core Infrastructure",
        "Bengaluru, India",
        "senior",
        "full_time",
        "india_ok",
        "Engineering manager role in Bengaluru.",
    ),
    (
        "Account Executive, Commercial & SMB (India)",
        "Bangalore",
        "mid",
        "full_time",
        "india_ok",
        "Account executive role in Bangalore, India.",
    ),
    (
        "AI Engineer",
        "Chicago",
        "mid",
        "full_time",
        "restricted",
        "AI engineer role in Chicago.",
    ),
    (
        "Android Engineer, Identity",
        "Seattle, WA; San Francisco, CA; New York City, NY",
        "mid",
        "full_time",
        "restricted",
        "Android engineer role in US cities.",
    ),
    (
        "Backend Engineer, Internationalisation",
        "Barcelona",
        "mid",
        "full_time",
        "restricted",
        "Backend engineer role in Barcelona.",
    ),
]


def test_real_titles_classification():
    """Test classification against 12 real titles from the database."""
    for title, location, exp_seniority, exp_job_type, exp_eligibility, desc in REAL_TITLES:
        job = _job(title, location, desc)
        classify_job(job)
        assert job.seniority == exp_seniority, (
            f"{title}: expected seniority={exp_seniority}, got {job.seniority}"
        )
        assert job.job_type == exp_job_type, (
            f"{title}: expected job_type={exp_job_type}, got {job.job_type}"
        )
        assert job.eligibility == exp_eligibility, (
            f"{title}: expected eligibility={exp_eligibility}, got {job.eligibility}"
        )


# ---------- Required new cases ----------


def test_senior_staff_engineer_with_interns_in_description():
    """'Senior Staff Engineer' + description 'mentor our interns' → senior (title wins)."""
    job = _job("Senior Staff Engineer", "Remote", "mentor our interns")
    classify_job(job)
    assert job.seniority == "senior", f"Expected senior, got {job.seniority}"
    assert job.job_type == "full_time"


def test_engineering_manager_with_graduate_degree():
    """'Engineering Manager' + description 'Graduate degree' → senior (manager wins)."""
    job = _job("Engineering Manager", "Remote", "Graduate degree required")
    classify_job(job)
    assert job.seniority == "senior", f"Expected senior, got {job.seniority}"
    assert job.job_type == "full_time"


def test_indianapolis_is_not_india():
    """'Indianapolis, IN' → restricted (whole-word 'india' does not match Indianapolis)."""
    job = _job("Software Engineer", "Indianapolis, IN", "")
    classify_job(job)
    assert job.eligibility == "restricted", f"Expected restricted, got {job.eligibility}"


def test_new_york_is_restricted():
    """'New York, NY' → restricted."""
    job = _job("Software Engineer", "New York, NY", "")
    classify_job(job)
    assert job.eligibility == "restricted", f"Expected restricted, got {job.eligibility}"


# ---------- Existing behavior preserved ----------


def test_internal_tools_engineer_not_internship():
    """'Internal Tools Engineer' must NOT be classified as an internship."""
    job = _job("Internal Tools Engineer", "Remote", "Build internal tools for the engineering team.")
    classify_job(job)
    assert job.job_type != "internship", f"Expected full_time, got {job.job_type}"
    assert job.seniority != "intern", f"Expected mid/senior, got {job.seniority}"
    assert job.job_type == "full_time"


def test_internship_keyword_in_title():
    """'Software Engineering Intern' → internship + intern seniority."""
    job = _job("Software Engineering Intern", "New York", "Summer internship role.")
    classify_job(job)
    assert job.job_type == "internship"
    assert job.seniority == "intern"


def test_internship_not_matched_in_international():
    """'intern' must not match inside 'international' or 'internal'."""
    job = _job("International Operations Manager", "London", "Manage international operations.")
    classify_job(job)
    assert job.job_type != "internship"
    assert job.seniority != "intern"


def test_remote_alone_is_not_india_ok():
    """'Remote' alone → eligibility unknown, not india_ok."""
    job = _job("Software Engineer", "Remote", "Fully remote role.")
    classify_job(job)
    assert job.eligibility == "unknown"


def test_min_experience_parsed():
    """'5+ years of experience' → min_experience=5."""
    job = _job("Senior Engineer", "USA", "Requires 5+ years of Python experience.")
    classify_job(job)
    assert job.min_experience == 5

    job2 = _job("Engineer", "USA", "Requires 3 years of experience.")
    classify_job(job2)
    assert job2.min_experience == 3


def test_no_experience_in_description():
    """No years mentioned → min_experience=None."""
    job = _job("Engineer", "USA", "Great role for engineers.")
    classify_job(job)
    assert job.min_experience is None


def test_senior_keywords():
    """Staff, principal, lead, manager → senior."""
    for title in [
        "Staff Engineer, Compute",
        "Principal Data Scientist",
        "Team Lead, Backend",
        "Senior Manager, Platform",
        "Engineering Manager, Core Infrastructure",
    ]:
        job = _job(title, "Remote", "")
        classify_job(job)
        assert job.seniority == "senior", f"{title}: expected senior, got {job.seniority}"


def test_entry_keywords():
    """Junior, entry, assistant, fresher → entry (manager wins over associate)."""
    for title in [
        "Junior Developer",
        "Entry Level Engineer",
        "Office Assistant",
        "Fresher - Software Engineer",
    ]:
        job = _job(title, "Remote", "")
        classify_job(job)
        assert job.seniority == "entry", f"{title}: expected entry, got {job.seniority}"


def test_senior_wins_over_entry():
    """'Associate Product Manager' → manager (senior) wins over associate (entry)."""
    job = _job("Associate Product Manager", "Remote", "")
    classify_job(job)
    assert job.seniority == "senior", f"Expected senior, got {job.seniority}"
