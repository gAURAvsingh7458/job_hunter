import html
import json
import logging
import os
import re
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Tuple, Optional

import requests
from sqlmodel import Session, select

from .database import engine
from .models import Job
from .classify import classify_job

logger = logging.getLogger(__name__)

REQUEST_TIMEOUT = 15
USER_AGENT = "CareerPilot/0.1 (https://example.com; contact@example.com)"

CACHE_DIR = os.path.join(os.path.dirname(__file__), ".cache")
SOURCES_PATH = os.path.join(os.path.dirname(__file__), "sources.json")

SOURCE_MAP = {
    "remotive": "fetch_remotive",
    "greenhouse": "fetch_greenhouse",
    "lever": "fetch_lever",
}


def _ensure_cache_dir():
    os.makedirs(CACHE_DIR, exist_ok=True)


def _cache_path(source: str) -> str:
    return os.path.join(CACHE_DIR, f"{source}_last_fetch.json")


def _should_fetch(source: str, ttl_hours: int) -> bool:
    """Check if enough time has passed since the last fetch for a source."""
    _ensure_cache_dir()
    path = _cache_path(source)
    if not os.path.exists(path):
        return True
    try:
        with open(path) as f:
            data = json.load(f)
        last = datetime.fromisoformat(data["last_fetch"])
        if datetime.now(timezone.utc) - last < timedelta(hours=ttl_hours):
            return False
    except (json.JSONDecodeError, KeyError, ValueError, OSError):
        return True
    return True


def _record_fetch(source: str):
    """Record the current time as the last fetch for a source."""
    _ensure_cache_dir()
    path = _cache_path(source)
    with open(path, "w") as f:
        json.dump({"last_fetch": datetime.now(timezone.utc).isoformat()}, f)


def _clean_html(raw: str | None) -> str:
    """Unescape HTML entities, strip tags, collapse whitespace."""
    if not raw:
        return ""
    text = html.unescape(raw)
    text = re.sub(r"<script.*?</script>", " ", text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"<style.*?</style>", " ", text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def _parse_posted_at(value: str | None) -> Optional[datetime]:
    """Parse an ISO-8601 datetime string into a timezone-aware datetime."""
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(value)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt
    except ValueError:
        return None


def _normalize_job(source: str, raw: Dict[str, Any]) -> Dict[str, Any]:
    """Normalize a raw job from any source into our common schema."""
    return {
        "source": source,
        "source_id": str(raw["source_id"]),
        "title": raw["title"],
        "company": raw.get("company") or "",
        "location": raw.get("location") or None,
        "remote": bool(raw.get("remote", False)),
        "salary_min": raw.get("salary_min"),
        "salary_max": raw.get("salary_max"),
        "salary_currency": raw.get("salary_currency"),
        "url": raw["url"],
        "description_raw": raw.get("description_raw") or "",
        "description_clean": raw.get("description_clean") or "",
        "posted_at": _parse_posted_at(raw.get("posted_at")),
    }


# ---------------------------------------------------------------------------
# Source fetchers
# ---------------------------------------------------------------------------

def fetch_remotive() -> Tuple[List[Dict[str, Any]], int, int]:
    """
    Fetch jobs from Remotive API.
    Returns (jobs, added_count, skipped_count). 'failed' is tracked by caller.
    """
    url = "https://remotive.com/api/remote-jobs"
    headers = {"User-Agent": USER_AGENT}
    resp = requests.get(url, headers=headers, timeout=REQUEST_TIMEOUT)
    resp.raise_for_status()
    data = resp.json()

    jobs = []
    for item in data.get("jobs", []):
        description = _clean_html(item.get("description", ""))
        jobs.append(
            _normalize_job(
                "remotive",
                {
                    "source_id": item["id"],
                    "title": item["title"],
                    "company": item.get("company_name", ""),
                    "location": item.get("candidate_required_location"),
                    "remote": True,
                    "salary_min": None,
                    "salary_max": None,
                    "url": item["url"],
                    "description_raw": item.get("description", ""),
                    "description_clean": description,
                    "posted_at": item.get("publication_date"),
                },
            )
        )
    return jobs, len(jobs), 0


def fetch_greenhouse(company: str) -> Tuple[List[Dict[str, Any]], int, int]:
    """
    Fetch jobs from a Greenhouse board.
    Returns (jobs, added_count, skipped_count).
    """
    url = f"https://boards-api.greenhouse.io/v1/boards/{company}/jobs?content=true"
    headers = {"User-Agent": USER_AGENT}
    resp = requests.get(url, headers=headers, timeout=REQUEST_TIMEOUT)
    resp.raise_for_status()
    data = resp.json()

    jobs = []
    for item in data.get("jobs", []):
        content = item.get("content") or ""
        description_clean = _clean_html(content)
        location_name = ""
        if item.get("location") and isinstance(item["location"], dict):
            location_name = item["location"].get("name", "")
        jobs.append(
            _normalize_job(
                "greenhouse",
                {
                    "source_id": item["id"],
                    "title": item["title"],
                    "company": item.get("company_name", company),
                    "location": location_name,
                    "remote": False,
                    "salary_min": None,
                    "salary_max": None,
                    "url": item["absolute_url"],
                    "description_raw": content,
                    "description_clean": description_clean,
                    "posted_at": item.get("updated_at") or item.get("first_published"),
                },
            )
        )
    return jobs, len(jobs), 0


def fetch_lever(company: str) -> Tuple[List[Dict[str, Any]], int, int]:
    """
    Fetch jobs from a Lever board.
    Returns (jobs, added_count, skipped_count).
    """
    url = f"https://api.lever.co/v0/postings/{company}?mode=json"
    headers = {"User-Agent": USER_AGENT}
    resp = requests.get(url, headers=headers, timeout=REQUEST_TIMEOUT)
    resp.raise_for_status()
    data = resp.json()

    jobs = []
    for item in data:
        description_clean = item.get("descriptionPlain") or _clean_html(item.get("description", ""))
        location_name = ""
        if item.get("categories") and isinstance(item["categories"], dict):
            location_name = item["categories"].get("location", "")
        created_at = item.get("createdAt")
        posted_at = None
        if created_at:
            try:
                posted_at = datetime.fromtimestamp(created_at / 1000, tz=timezone.utc).isoformat()
            except (ValueError, OSError):
                posted_at = None

        # Lever provides salaryRange with min/max/currency — keep as-is, no conversion
        salary_range = item.get("salaryRange") or {}
        salary_min = salary_range.get("min") if salary_range else None
        salary_max = salary_range.get("max") if salary_range else None
        salary_currency = salary_range.get("currency") if salary_range else None

        jobs.append(
            _normalize_job(
                "lever",
                {
                    "source_id": item["id"],
                    "title": item.get("text", ""),
                    "company": company,
                    "location": location_name,
                    "remote": item.get("categories", {}).get("workplaceType") == "remote",
                    "salary_min": salary_min,
                    "salary_max": salary_max,
                    "salary_currency": salary_currency,
                    "url": item.get("hostedUrl") or item.get("applyUrl", ""),
                    "description_raw": item.get("description", ""),
                    "description_clean": description_clean,
                    "posted_at": posted_at,
                },
            )
        )
    return jobs, len(jobs), 0


# ---------------------------------------------------------------------------
# Orchestration
# ---------------------------------------------------------------------------

def _load_sources() -> Dict[str, Any]:
    with open(SOURCES_PATH) as f:
        return json.load(f)


def ingest_all(db: Session) -> Dict[str, Dict[str, int]]:
    """
    Ingest jobs from all enabled sources.
    Returns per-source counts: {source: {added, skipped, failed}}.
    Skips duplicates by (source, source_id). Deletes pre-existing mock jobs.
    """
    # Delete pre-existing mock jobs so Sprint 0 mocks don't linger
    mock_jobs = db.exec(select(Job).where(Job.source == "mock")).all()
    for j in mock_jobs:
        db.delete(j)
    db.commit()

    sources = _load_sources()
    results: Dict[str, Dict[str, int]] = {}

    for source_name, source_cfg in sources.items():
        if not source_cfg.get("enabled", False):
            results[source_name] = {"added": 0, "skipped": 0, "failed": 0}
            continue

        ttl = source_cfg.get("cache_ttl_hours", 6)
        counts = {"added": 0, "skipped": 0, "failed": 0, "cached": 0}

        # If the job table is empty, ignore cache TTL so we can populate it.
        # Remotive's 6-hour rate limit still applies via its cache file.
        table_empty = db.exec(select(Job)).first() is None

        try:
            fetcher = SOURCE_MAP[source_name]
        except KeyError:
            logger.warning("No fetcher for source %s", source_name)
            counts["failed"] = 1
            results[source_name] = counts
            continue

        # Rate-limit check (bypassed when table is empty)
        if not table_empty and not _should_fetch(source_name, ttl):
            logger.info("Skipping %s: fetched within ttl (%sh)", source_name, ttl)
            counts["cached"] = 1
            results[source_name] = counts
            continue

        try:
            if fetcher == "fetch_remotive":
                jobs, _, _ = globals()[fetcher]()
            elif fetcher == "fetch_greenhouse":
                all_jobs: List[Dict[str, Any]] = []
                for company in source_cfg.get("companies", []):
                    js, _, _ = globals()[fetcher](company)
                    all_jobs.extend(js)
                jobs = all_jobs
            elif fetcher == "fetch_lever":
                all_jobs = []
                for company in source_cfg.get("companies", []):
                    js, _, _ = globals()[fetcher](company)
                    all_jobs.extend(js)
                jobs = all_jobs
            else:
                jobs = []

            _record_fetch(source_name)

            for raw_job in jobs:
                existing = db.exec(
                    select(Job).where(
                        Job.source == raw_job["source"],
                        Job.source_id == raw_job["source_id"],
                    )
                ).first()
                if existing:
                    counts["skipped"] += 1
                    continue

                job = Job(**raw_job)
                classify_job(job)
                db.add(job)
                counts["added"] += 1

            db.commit()

        except Exception as exc:  # noqa: BLE001
            logger.exception("Source %s failed: %s", source_name, exc)
            db.rollback()
            counts["failed"] = 1

        results[source_name] = counts

    return results
