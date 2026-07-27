"""Concrete job board adapters.

Public/board APIs preferred. LinkedIn/Indeed/Workday require credentials or
ToS review — enabled only when explicitly configured.
"""

from __future__ import annotations

from typing import Any

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from career_os.core.logging import get_logger
from career_os.jobs.models import JobPosting

log = get_logger(__name__)


class GreenhouseSource:
    name = "greenhouse"

    def __init__(self, board_tokens: list[str] | None = None) -> None:
        # Public Greenhouse board API: https://boards-api.greenhouse.io/v1/boards/{token}/jobs
        self.board_tokens = board_tokens or []

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=8))
    def _fetch_board(self, token: str) -> list[JobPosting]:
        url = f"https://boards-api.greenhouse.io/v1/boards/{token}/jobs"
        with httpx.Client(timeout=30.0) as client:
            resp = client.get(url, params={"content": "true"})
            resp.raise_for_status()
            data = resp.json()
        jobs: list[JobPosting] = []
        for item in data.get("jobs", []):
            loc = None
            if item.get("location"):
                loc = item["location"].get("name")
            jobs.append(
                JobPosting(
                    source=self.name,
                    company=token,
                    title=item.get("title") or "Unknown",
                    location=loc,
                    url=item.get("absolute_url"),
                    description=item.get("content"),
                    external_id=str(item.get("id")) if item.get("id") else None,
                    raw=item,
                )
            )
        return jobs

    def fetch(self, query: dict) -> list[JobPosting]:
        tokens = query.get("greenhouse_boards") or self.board_tokens
        results: list[JobPosting] = []
        for token in tokens:
            try:
                results.extend(self._fetch_board(token))
            except Exception as exc:  # noqa: BLE001 — isolate board failures
                log.warning("Greenhouse board %s failed: %s", token, exc)
        return _filter_keywords(results, query.get("keywords") or [])


class LeverSource:
    name = "lever"

    def __init__(self, company_slugs: list[str] | None = None) -> None:
        self.company_slugs = company_slugs or []

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=8))
    def _fetch_company(self, slug: str) -> list[JobPosting]:
        url = f"https://api.lever.co/v0/postings/{slug}"
        with httpx.Client(timeout=30.0) as client:
            resp = client.get(url, params={"mode": "json"})
            resp.raise_for_status()
            data = resp.json()
        jobs: list[JobPosting] = []
        for item in data:
            jobs.append(
                JobPosting(
                    source=self.name,
                    company=slug,
                    title=item.get("text") or "Unknown",
                    location=(item.get("categories") or {}).get("location"),
                    url=item.get("hostedUrl") or item.get("applyUrl"),
                    description=item.get("descriptionPlain") or item.get("description"),
                    external_id=item.get("id"),
                    raw=item,
                )
            )
        return jobs

    def fetch(self, query: dict) -> list[JobPosting]:
        slugs = query.get("lever_companies") or self.company_slugs
        results: list[JobPosting] = []
        for slug in slugs:
            try:
                results.extend(self._fetch_company(slug))
            except Exception as exc:  # noqa: BLE001
                log.warning("Lever company %s failed: %s", slug, exc)
        return _filter_keywords(results, query.get("keywords") or [])


class AshbySource:
    name = "ashby"

    def __init__(self, board_names: list[str] | None = None) -> None:
        self.board_names = board_names or []

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=8))
    def _fetch_board(self, name: str) -> list[JobPosting]:
        url = f"https://api.ashbyhq.com/posting-api/job-board/{name}"
        with httpx.Client(timeout=30.0) as client:
            resp = client.get(url)
            resp.raise_for_status()
            data = resp.json()
        jobs: list[JobPosting] = []
        for item in data.get("jobs", []):
            jobs.append(
                JobPosting(
                    source=self.name,
                    company=name,
                    title=item.get("title") or "Unknown",
                    location=item.get("location"),
                    url=item.get("jobUrl"),
                    description=item.get("descriptionPlain") or item.get("descriptionHtml"),
                    external_id=item.get("id"),
                    remote_type="remote" if item.get("isRemote") else None,
                    raw=item,
                )
            )
        return jobs

    def fetch(self, query: dict) -> list[JobPosting]:
        boards = query.get("ashby_boards") or self.board_names
        results: list[JobPosting] = []
        for board in boards:
            try:
                results.extend(self._fetch_board(board))
            except Exception as exc:  # noqa: BLE001
                log.warning("Ashby board %s failed: %s", board, exc)
        return _filter_keywords(results, query.get("keywords") or [])


class RemoteOKSource:
    name = "remoteok"

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=8))
    def fetch(self, query: dict) -> list[JobPosting]:
        with httpx.Client(timeout=30.0, headers={"User-Agent": "career-os/0.1"}) as client:
            resp = client.get("https://remoteok.com/api")
            resp.raise_for_status()
            data = resp.json()
        jobs: list[JobPosting] = []
        for item in data:
            if not isinstance(item, dict) or not item.get("position"):
                continue
            jobs.append(
                JobPosting(
                    source=self.name,
                    company=str(item.get("company") or "Unknown"),
                    title=str(item.get("position")),
                    location=str(item.get("location") or "Remote"),
                    remote_type="remote",
                    url=item.get("url") or item.get("apply_url"),
                    description=item.get("description"),
                    salary_text=str(item.get("salary_min") or ""),
                    external_id=str(item.get("id")) if item.get("id") else None,
                    raw=item,
                )
            )
        return _filter_keywords(jobs, query.get("keywords") or [])


class StaticFixtureSource:
    """Offline/demo source for tests and local dry-runs."""

    name = "fixture"

    def __init__(self, jobs: list[JobPosting] | None = None) -> None:
        self.jobs = jobs or []

    def fetch(self, query: dict) -> list[JobPosting]:
        return _filter_keywords(list(self.jobs), query.get("keywords") or [])


class DisabledSource:
    """Placeholder for ToS-sensitive boards (LinkedIn, Indeed, Workday, Google Jobs)."""

    def __init__(self, name: str) -> None:
        self.name = name

    def fetch(self, query: dict) -> list[JobPosting]:
        log.info(
            "Source %s is disabled until product owner enables it with credentials/ToS approval",
            self.name,
        )
        return []


def _filter_keywords(jobs: list[JobPosting], keywords: list[str]) -> list[JobPosting]:
    if not keywords:
        return jobs
    keys = [k.lower() for k in keywords]
    out: list[JobPosting] = []
    for job in jobs:
        blob = f"{job.title} {job.description or ''} {job.company}".lower()
        if any(k in blob for k in keys):
            out.append(job)
    return out


def default_sources(config: dict[str, Any] | None = None) -> list[Any]:
    config = config or {}
    sources: list[Any] = [
        GreenhouseSource(config.get("greenhouse_boards")),
        LeverSource(config.get("lever_companies")),
        AshbySource(config.get("ashby_boards")),
        RemoteOKSource(),
        DisabledSource("linkedin"),
        DisabledSource("indeed"),
        DisabledSource("workday"),
        DisabledSource("google_jobs"),
        DisabledSource("company_sites"),
    ]
    return sources
