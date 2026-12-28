from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Session, select
from typing import List, Optional
from datetime import datetime, timedelta

from .database import engine, create_db_and_tables, get_session
from .models import (
    Job,
    JobRead,
    Profile,
    ProfileRead,
    ProfileUpdate,
    Activity,
    ActivityRead,
)
from pydantic import BaseModel


class StatusChange(BaseModel):
    status: str
from .ingest import ingest_all
from .match import match_jobs
from .migrate import migrate

app = FastAPI(title="CareerPilot", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    create_db_and_tables()
    with Session(engine) as session:
        migrate(session)


# ---------- Jobs ----------

@app.get("/jobs", response_model=List[JobRead])
def list_jobs(session: Session = Depends(get_session)):
    jobs = session.exec(select(Job)).all()
    return jobs


@app.get("/jobs/matched", response_model=List[JobRead])
def matched_jobs(
    session: Session = Depends(get_session),
    job_type: Optional[str] = Query(None),
    seniority: Optional[str] = Query(None),
    eligibility: Optional[str] = Query(None),
    show_hidden: bool = Query(False),
    status: Optional[str] = Query(None, description="Filter by application status"),
):
    jobs = session.exec(select(Job)).all()

    # Apply classification-based filters (always, with or without profile)
    filtered = []
    for job in jobs:
        # Default: hide ignored jobs unless show_hidden
        if not show_hidden and job.status == "ignored":
            continue

        # Default: hide senior and restricted jobs unless show_hidden
        if not show_hidden:
            if job.seniority == "senior":
                continue
            if job.eligibility == "restricted":
                continue

        if job_type and job.job_type != job_type:
            continue
        if seniority and job.seniority != seniority:
            continue
        if eligibility and job.eligibility != eligibility:
            continue
        if status and job.status != status:
            continue

        filtered.append(job)

    profile = session.exec(select(Profile)).first()
    if not profile:
        return filtered
    return match_jobs(filtered, profile)


@app.get("/jobs/hidden-count")
def hidden_count(session: Session = Depends(get_session)):
    """Return how many jobs would be hidden by default filters."""
    jobs = session.exec(select(Job)).all()
    hidden = 0
    for job in jobs:
        if job.status == "ignored":
            hidden += 1
            continue
        if job.seniority == "senior" or job.eligibility == "restricted":
            hidden += 1
    return {"hidden": hidden, "total": len(jobs)}


@app.get("/jobs/applications-count")
def applications_count(session: Session = Depends(get_session)):
    """Count jobs with status=applied in the last 7 days."""
    cutoff = datetime.utcnow() - timedelta(days=7)
    jobs = session.exec(
        select(Job).where(Job.status == "applied")
    ).all()
    count = 0
    for job in jobs:
        # Count if there's an activity showing applied within last 7 days,
        # or if the job was recently fetched (fallback for directly-created jobs)
        acts = session.exec(
            select(Activity).where(
                Activity.job_id == job.id,
                Activity.new_status == "applied",
                Activity.changed_at >= cutoff,
            )
        ).all()
        if acts or (job.fetched_at and job.fetched_at >= cutoff):
            count += 1
    return {"count": count}


@app.patch("/jobs/{job_id}/status")
def change_status(
    job_id: int,
    payload: StatusChange,
    session: Session = Depends(get_session),
):
    valid_statuses = [
        "new",
        "shortlisted",
        "applied",
        "interview",
        "offer",
        "rejected",
        "ignored",
    ]
    new_status = payload.status
    if new_status not in valid_statuses:
        raise HTTPException(status_code=400, detail=f"Invalid status: {new_status}")

    job = session.get(Job, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    old_status = job.status
    job.status = new_status
    session.add(job)

    activity = Activity(
        job_id=job.id,
        old_status=old_status,
        new_status=new_status,
        changed_at=datetime.utcnow(),
    )
    session.add(activity)
    session.commit()
    session.refresh(job)
    return job


@app.get("/tracker", response_model=List[JobRead])
def tracker(session: Session = Depends(get_session)):
    """Return all jobs grouped by status (frontend groups them)."""
    jobs = session.exec(select(Job)).all()
    return jobs


@app.get("/jobs/hidden-count")
def hidden_count(session: Session = Depends(get_session)):
    """Return how many jobs would be hidden by default filters."""
    jobs = session.exec(select(Job)).all()
    hidden = 0
    for job in jobs:
        if job.seniority == "senior" or job.eligibility == "restricted":
            hidden += 1
    return {"hidden": hidden, "total": len(jobs)}


@app.get("/jobs/{job_id}", response_model=JobRead)
def get_job(job_id: int, session: Session = Depends(get_session)):
    job = session.get(Job, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@app.post("/ingest")
def ingest(session: Session = Depends(get_session)):
    results = ingest_all(session)
    total_added = sum(v["added"] for v in results.values())
    total_skipped = sum(v["skipped"] for v in results.values())
    total_failed = sum(v["failed"] for v in results.values())
    return {
        "sources": results,
        "added": total_added,
        "skipped": total_skipped,
        "failed": total_failed,
    }


# ---------- Profile ----------

@app.get("/profile", response_model=ProfileRead)
def get_profile(session: Session = Depends(get_session)):
    profile = session.exec(select(Profile)).first()
    if not profile:
        profile = Profile()
        session.add(profile)
        session.commit()
        session.refresh(profile)
    return profile


@app.put("/profile", response_model=ProfileRead)
def update_profile(update: ProfileUpdate, session: Session = Depends(get_session)):
    profile = session.exec(select(Profile)).first()
    if not profile:
        profile = Profile(**update.model_dump())
        session.add(profile)
    else:
        for field, value in update.model_dump(exclude_unset=True).items():
            setattr(profile, field, value)
    profile.updated_at = datetime.utcnow()
    session.add(profile)
    session.commit()
    session.refresh(profile)
    return profile


@app.get("/health")
def health():
    return {"status": "ok"}
