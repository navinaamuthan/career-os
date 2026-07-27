"""Job models and discovery adapters."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol

from career_os.core.text import content_hash


@dataclass
class JobPosting:
    source: str
    company: str
    title: str
    location: str | None = None
    remote_type: str | None = None
    url: str | None = None
    description: str | None = None
    salary_text: str | None = None
    posted_at: str | None = None
    external_id: str | None = None
    raw: dict = field(default_factory=dict)

    def hash(self) -> str:
        return content_hash(
            self.source,
            self.company,
            self.title,
            self.location or "",
            self.url or "",
            (self.description or "")[:500],
        )


class JobSource(Protocol):
    name: str

    def fetch(self, query: dict) -> list[JobPosting]:
        ...


def normalize_posting(job: JobPosting) -> JobPosting:
    job.company = " ".join(job.company.split()).strip()
    job.title = " ".join(job.title.split()).strip()
    if job.location:
        job.location = " ".join(job.location.split()).strip()
    remote_hints = ("remote", "hybrid", "onsite", "on-site")
    if not job.remote_type and job.location:
        loc = job.location.lower()
        for hint in remote_hints:
            if hint in loc:
                job.remote_type = hint.replace("-", "")
                break
    return job


def dedupe_postings(jobs: list[JobPosting]) -> list[JobPosting]:
    seen: set[str] = set()
    out: list[JobPosting] = []
    for job in jobs:
        job = normalize_posting(job)
        h = job.hash()
        if h in seen:
            continue
        seen.add(h)
        out.append(job)
    return out
