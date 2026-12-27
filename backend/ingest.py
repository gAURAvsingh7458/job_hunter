from typing import List
from datetime import datetime, timedelta
from sqlmodel import Session, select
from .database import engine
from .models import Job


MOCK_JOBS = [
    {
        "source": "mock",
        "source_id": "mock-001",
        "title": "Backend Engineer (Python / FastAPI)",
        "company": "Orbital Systems",
        "location": "Remote",
        "remote": True,
        "salary_min": 120000,
        "salary_max": 170000,
        "url": "https://example.com/jobs/1",
        "description_raw": "We are looking for a Backend Engineer with Python, FastAPI, PostgreSQL, Docker, AWS. 3+ years experience.",
        "description_clean": "python fastapi postgresql docker aws backend engineer",
        "posted_at": datetime.utcnow() - timedelta(days=1),
    },
    {
        "source": "mock",
        "source_id": "mock-002",
        "title": "Senior AI Engineer",
        "company": "Nebula AI",
        "location": "San Francisco, CA",
        "remote": False,
        "salary_min": 160000,
        "salary_max": 240000,
        "url": "https://example.com/jobs/2",
        "description_raw": "Senior AI Engineer. LLMs, RAG, LangChain, PyTorch, Python, vector databases. Lead agentic workflows.",
        "description_clean": "llm rag langchain pytorch python vector database ai engineer agents",
        "posted_at": datetime.utcnow() - timedelta(days=2),
    },
    {
        "source": "mock",
        "source_id": "mock-003",
        "title": "Full Stack Software Engineer",
        "company": "Prism Commerce",
        "location": "New York, NY",
        "remote": True,
        "salary_min": 130000,
        "salary_max": 185000,
        "url": "https://example.com/jobs/3",
        "description_raw": "Full stack role: React, TypeScript, Node.js, PostgreSQL, Redis. Consumer product focus.",
        "description_clean": "react typescript node.js postgresql redis full stack engineer",
        "posted_at": datetime.utcnow() - timedelta(hours=6),
    },
    {
        "source": "mock",
        "source_id": "mock-004",
        "title": "DevOps Engineer",
        "company": "Cloudworks",
        "location": "Austin, TX",
        "remote": True,
        "salary_min": 110000,
        "salary_max": 150000,
        "url": "https://example.com/jobs/4",
        "description_raw": "DevOps Engineer with Kubernetes, Terraform, AWS, CI/CD, Python scripting.",
        "description_clean": "kubernetes terraform aws cicd python devops engineer",
        "posted_at": datetime.utcnow() - timedelta(days=3),
    },
    {
        "source": "mock",
        "source_id": "mock-005",
        "title": "Data Engineer",
        "company": "Vertex Data",
        "location": "Remote",
        "remote": True,
        "salary_min": 125000,
        "salary_max": 175000,
        "url": "https://example.com/jobs/5",
        "description_raw": "Data Engineer. Python, SQL, Spark, Airflow, dbt, AWS S3, Snowflake.",
        "description_clean": "python sql spark airflow dbt aws s3 snowflake data engineer",
        "posted_at": datetime.utcnow() - timedelta(days=5),
    },
]


def fetch_greenhouse_stub(company_short_name: str) -> List[dict]:
    """
    Placeholder for real Greenhouse board API:
    https://boards-api.greenhouse.io/v1/boards/{company_short_name}/jobs?content=true
    Returns list of normalized job dicts.
    """
    # Real implementation would use requests.get(...) here.
    return []


def ingest_sample_jobs(db: Session):
    """Seed Sprint 0 with mock jobs so the dashboard works immediately."""
    existing = db.exec(select(Job).where(Job.source == "mock")).all()
    if existing:
        return existing

    jobs = []
    for data in MOCK_JOBS:
        job = Job(**data)
        db.add(job)
        jobs.append(job)
    db.commit()
    for j in jobs:
        db.refresh(j)
    return jobs


def ingest_all(db: Session):
    """Run every ingestion source. Replace stubs with real API keys later."""
    jobs = ingest_sample_jobs(db)
    # jobs += fetch_greenhouse_stub("stripe")   # example
    return jobs
