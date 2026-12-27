from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Session, select
from typing import List, Optional
from datetime import datetime

from .database import engine, create_db_and_tables, get_session
from .models import Job, JobRead, Profile, ProfileRead, ProfileUpdate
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
):
    jobs = session.exec(select(Job)).all()

    # Apply classification-based filters (always, with or without profile)
    filtered = []
    for job in jobs:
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
