from fastapi.testclient import TestClient
from backend.main import app
from backend.models import Job, Profile, Activity
from backend.database import engine, create_db_and_tables
from sqlmodel import Session, select, delete


def setup_function():
    """Create a fresh DB and clear all data for each test."""
    create_db_and_tables()
    with Session(engine) as session:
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
    with Session(engine) as session:
        job = _make_job(session, "new")
    client = _client()
    resp = client.patch(f"/jobs/{job.id}/status", json={"status": "shortlisted"})
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert data["status"] == "shortlisted"
    # Verify activity recorded
    with Session(engine) as session:
        acts = session.exec(
            select(Activity).where(Activity.job_id == job.id)
        ).all()
        assert len(acts) == 1
        assert acts[0].old_status == "new"
        assert acts[0].new_status == "shortlisted"


def test_change_status_shortlisted_to_applied():
    with Session(engine) as session:
        job = _make_job(session, "shortlisted")
    client = _client()
    resp = client.patch(f"/jobs/{job.id}/status", json={"status": "applied"})
    assert resp.status_code == 200, resp.text
    assert resp.json()["status"] == "applied"


def test_change_status_invalid():
    with Session(engine) as session:
        job = _make_job(session, "new")
    client = _client()
    resp = client.patch(f"/jobs/{job.id}/status", json={"status": "not_a_status"})
    assert resp.status_code == 400


def test_change_status_not_found():
    client = _client()
    resp = client.patch("/jobs/99999/status", json={"status": "applied"})
    assert resp.status_code == 404


def test_applications_count():
    with Session(engine) as session:
        _make_job(session, "applied")
        _make_job(session, "applied")
        _make_job(session, "new")
        _make_job(session, "interview")
    client = _client()
    resp = client.get("/jobs/applications-count")
    assert resp.status_code == 200
    assert resp.json()["count"] == 2


def test_tracker_returns_all_jobs():
    with Session(engine) as session:
        _make_job(session, "new")
        _make_job(session, "applied")
    client = _client()
    resp = client.get("/tracker")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 2


def test_matched_hides_ignored_by_default():
    with Session(engine) as session:
        _make_job(session, "new")
        _make_job(session, "ignored")
    client = _client()
    resp = client.get("/jobs/matched")
    assert resp.status_code == 200
    data = resp.json()
    statuses = [j["status"] for j in data]
    assert "ignored" not in statuses


def test_matched_shows_ignored_with_show_hidden():
    with Session(engine) as session:
        _make_job(session, "new")
        _make_job(session, "ignored")
    client = _client()
    resp = client.get("/jobs/matched?show_hidden=true")
    assert resp.status_code == 200
    data = resp.json()
    statuses = [j["status"] for j in data]
    assert "ignored" in statuses
