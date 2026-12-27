from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Session, select
from typing import List

from .database import engine, create_db_and_tables, get_session
from .models import Job, JobRead, Profile, ProfileRead, ProfileUpdate
from .ingest import ingest_all
from .match import match_jobs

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


# ---------- Jobs ----------

@app.get("/jobs", response_model=List[JobRead])
def list_jobs(session: Session = Depends(get_session)):
    jobs = session.exec(select(Job)).all()
    return jobs


@app.get("/jobs/matched", response_model=List[JobRead])
def matched_jobs(session: Session = Depends(get_session)):
    jobs = session.exec(select(Job)).all()
    profile = session.exec(select(Profile)).first()
    if not profile:
        # return raw jobs unranked if no profile yet
        return jobs
    return match_jobs(jobs, profile)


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


from datetime import datetime  # noqa: E402


@app.get("/health")
def health():
    return {"status": "ok"}
