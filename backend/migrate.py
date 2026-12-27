from sqlmodel import SQLModel, create_engine, Session, select, text
from .database import engine
from .models import Job
from .classify import classify_job


def migrate(db: Session) -> None:
    """Add new columns to the job table if they don't exist, then classify all jobs."""
    columns = {
        "job_type": "VARCHAR",
        "seniority": "VARCHAR",
        "eligibility": "VARCHAR",
        "min_experience": "INTEGER",
        "salary_currency": "VARCHAR",
    }

    for col_name, col_type in columns.items():
        try:
            db.exec(text(f"ALTER TABLE job ADD COLUMN {col_name} {col_type}"))
            db.commit()
        except Exception:
            # Column already exists — ignore
            db.rollback()

    # Classify all existing jobs that aren't classified yet
    jobs = db.exec(select(Job)).all()
    for job in jobs:
        if job.job_type is None:
            classify_job(job)
    db.commit()
