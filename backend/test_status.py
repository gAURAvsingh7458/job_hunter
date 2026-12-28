from fastapi.testclient import TestClient
from backend.main import app
from backend.models import Job, Profile, Activity
import backend.database as db_module
from backend.database import create_db_and_tables
from sqlmodel import Session, select, delete


def setup_function():
    """Create a fresh DB and clear all data for each test."""
    create_db_and_tables()
    with Session(db_module.engine) as session:
        session.exec(delete(Activity))
        session.exec(delete(Job))
        session.exec(delete(Profile))
        session.commit()


def _make_job(session: Session, status: str | None = None) -> Job:
    job = Job(
        source="test",
        source_id=f"test-{status or 'new'}",
        title="Software Engineer",
        company="TestCo",
        location="Remote",
        remote=True,
        url="https://example.com/job/1",
        description_raw="",
        description_clean="",
        status=status,
    )
    session.add(job)
    session.commit()
    session.refresh(job)
    return job



def _client():
    return TestClient(app)


def test_change_status_new_to_shortlisted():
    with Session(db_module.engine) as session:
        job = _make_job(session, "new")
    client = _client()
    resp = client.patch(f"/jobs/{job.id}/status", json={"status": "shortlisted"})
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert data["status"] == "shortlisted"
    # Verify activity recorded
    with Session(db_module.engine) as session:
        acts = session.exec(
            select(Activity).where(Activity.job_id == job.id)
        ).all()
        assert len(acts) == 1
        assert acts[0].old_status == "new"
        assert acts[0].new_status == "shortlisted"


def test_change_status_shortlisted_to_applied():
    with Session(db_module.engine) as session:
        job = _make_job(session, "shortlisted")
    client = _client()
    resp = client.patch(f"/jobs/{job.id}/status", json={"status": "applied"})
    assert resp.status_code == 200, resp.text
    assert resp.json()["status"] == "applied"


def test_change_status_invalid():
    with Session(db_module.engine) as session:
        job = _make_job(session, "new")
    client = _client()
    resp = client.patch(f"/jobs/{job.id}/status", json={"status": "not_a_status"})
    assert resp.status_code == 400


def test_change_status_not_found():
    client = _client()
    resp = client.patch("/jobs/99999/status", json={"status": "applied"})
    assert resp.status_code == 404


def test_applications_count():
    """Count distinct jobs with activity new_status='applied' in last 7 days,
    whatever their current status. No fetched_at fallback."""
    from datetime import datetime, timedelta

    with Session(db_module.engine) as session:
        # Job 1: applied yesterday, still "applied" → COUNTED
        j1 = _make_job(session, "applied")
        a1 = Activity(
            job_id=j1.id,
            old_status="new",
            new_status="applied",
            changed_at=datetime.utcnow() - timedelta(days=1),
        )
        session.add(a1)

        # Job 2: applied yesterday, now "interview" → COUNTED (current status doesn't matter)
        j2 = _make_job(session, "interview")
        a2a = Activity(
            job_id=j2.id,
            old_status="new",
            new_status="applied",
            changed_at=datetime.utcnow() - timedelta(days=1),
        )
        a2b = Activity(
            job_id=j2.id,
            old_status="applied",
            new_status="interview",
            changed_at=datetime.utcnow(),
        )
        session.add(a2a)
        session.add(a2b)

        # Job 3: applied 10 days ago → NOT COUNTED (outside 7-day window)
        j3 = _make_job(session, "applied")
        a3 = Activity(
            job_id=j3.id,
            old_status="new",
            new_status="applied",
            changed_at=datetime.utcnow() - timedelta(days=10),
        )
        session.add(a3)

        # Job 4: never applied → NOT COUNTED
        _make_job(session, "new")

        session.commit()

    client = _client()
    resp = client.get("/jobs/applications-count")
    assert resp.status_code == 200
    assert resp.json()["count"] == 2, f"Expected 2, got {resp.json()['count']}"


def test_tracker_returns_all_jobs():
    with Session(db_module.engine) as session:
        _make_job(session, "new")
        _make_job(session, "applied")
    client = _client()
    resp = client.get("/tracker")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 2


def test_matched_hides_ignored_by_default():
    with Session(db_module.engine) as session:
        _make_job(session, "new")
        _make_job(session, "ignored")
    client = _client()
    resp = client.get("/jobs/matched")
    assert resp.status_code == 200
    data = resp.json()
    statuses = [j["status"] for j in data]
    assert "ignored" not in statuses


def test_matched_shows_ignored_with_show_hidden():
    with Session(db_module.engine) as session:
        _make_job(session, "new")
        _make_job(session, "ignored")
    client = _client()
    resp = client.get("/jobs/matched?show_hidden=true")
    assert resp.status_code == 200
    data = resp.json()
    statuses = [j["status"] for j in data]
    assert "ignored" in statuses
