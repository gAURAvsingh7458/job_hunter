from sqlmodel import SQLModel, create_engine, Session, select, text
from .database import engine
from .models import Job, Activity
from .classify import classify_job


def migrate(db: Session) -> None:
    """Add new columns to the job table if they don't exist, then classify all jobs."""
    columns = {
        "job_type": "VARCHAR",
        "seniority": "VARCHAR",
        "eligibility": "VARCHAR",
        "min_experience": "INTEGER",
        "salary_currency": "VARCHAR",
        "status": "VARCHAR",
    }

    for col_name, col_type in columns.items():
        try:
            db.exec(text(f"ALTER TABLE job ADD COLUMN {col_name} {col_type}"))
            db.commit()
        except Exception:
            # Column already exists — ignore
            db.rollback()

    # Create activity table if it doesn't exist
    try:
        db.exec(
            text(
                "CREATE TABLE IF NOT EXISTS activity ("
                "id INTEGER PRIMARY KEY AUTOINCREMENT, "
                "job_id INTEGER NOT NULL REFERENCES job(id), "
                "old_status VARCHAR, "
                "new_status VARCHAR NOT NULL, "
                "changed_at DATETIME NOT NULL)"
            )
        )
        db.commit()
    except Exception:
        db.rollback()

    # Reclassify ALL existing jobs (not only rows where job_type is null)
    jobs = db.exec(select(Job)).all()
    for job in jobs:
        classify_job(job)
    db.commit()
