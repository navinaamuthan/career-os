"""Job discovery service: fetch → normalize → dedupe → persist."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from career_os.core.db import Database, JobRow, get_database, utc_now
from career_os.core.logging import get_logger
from career_os.core.text import load_yaml
from career_os.jobs.models import JobPosting, dedupe_postings
from career_os.jobs.sources import default_sources

log = get_logger(__name__)


def build_query(root: Path) -> dict[str, Any]:
    prefs = load_yaml(root / "profile" / "preferences.yaml")
    search = prefs.get("search", {})
    discovery = load_yaml(root / "config" / "job_sources.yaml") if (
        root / "config" / "job_sources.yaml"
    ).is_file() else {}
    return {
        "keywords": search.get("keywords") or [],
        "countries": search.get("countries") or [],
        "remote": search.get("remote"),
        "greenhouse_boards": discovery.get("greenhouse_boards") or [],
        "lever_companies": discovery.get("lever_companies") or [],
        "ashby_boards": discovery.get("ashby_boards") or [],
        "enabled_sources": discovery.get("enabled_sources"),
    }


def discover_jobs(
    root: Path,
    db: Database | None = None,
    sources: list[Any] | None = None,
    persist: bool = True,
) -> list[JobPosting]:
    query = build_query(root)
    sources = sources if sources is not None else default_sources(query)
    enabled = query.get("enabled_sources")
    collected: list[JobPosting] = []
    for source in sources:
        if enabled and source.name not in enabled and source.name != "fixture":
            continue
        try:
            found = source.fetch(query)
            log.info("Source %s returned %s jobs", source.name, len(found))
            collected.extend(found)
        except Exception as exc:  # noqa: BLE001
            log.warning("Source %s error: %s", getattr(source, "name", source), exc)
    jobs = dedupe_postings(collected)
    if persist:
        db = db or get_database(root)
        _persist(db, jobs)
    return jobs


def _persist(db: Database, jobs: list[JobPosting]) -> int:
    inserted = 0
    with db.session() as session:
        for job in jobs:
            exists = (
                session.query(JobRow)
                .filter_by(source=job.source, content_hash=job.hash())
                .first()
            )
            if exists:
                continue
            session.add(
                JobRow(
                    external_id=job.external_id,
                    source=job.source,
                    company=job.company,
                    title=job.title,
                    location=job.location,
                    remote_type=job.remote_type,
                    url=job.url,
                    description=job.description,
                    salary_text=job.salary_text,
                    posted_at=job.posted_at,
                    discovered_at=utc_now(),
                    raw_json=json.dumps(job.raw) if job.raw else None,
                    content_hash=job.hash(),
                )
            )
            inserted += 1
        session.commit()
    log.info("Persisted %s new jobs", inserted)
    return inserted
