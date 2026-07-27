"""End-to-end orchestration pipeline (Phase 13)."""

from __future__ import annotations

import json
from pathlib import Path

from career_os.agents.registry import (
    AnalyticsAgent,
    ApplicationAgent,
    JobRankingAgent,
    JobSearchAgent,
    PortfolioAgent,
)
from career_os.analytics.reports import compute_analytics
from career_os.applications.manager import list_applications
from career_os.core.db import JobRow, RankingRow, get_database
from career_os.core.logging import get_logger
from career_os.core.notifications import notify
from career_os.core.text import write_text
from career_os.jobs.models import JobPosting

log = get_logger(__name__)


def run_pipeline(
    root: Path,
    create_packs_for: str = "perfect_fit",
    max_packs: int = 5,
    prepare_playwright: bool = False,
) -> dict:
    """
    Scheduler flow:
      Search → Normalize/Dedupe/Persist → Rank → Categorize
      → Generate resume/cover for top fits → Application folders
      → Dashboard data / analytics → Notify → optional Playwright prep
      → Wait for approval (human submit)
    """
    summary: dict = {"steps": []}

    search = JobSearchAgent().run(root, persist=True)
    summary["steps"].append({"agent": search.agent, "message": search.message})

    ranking = JobRankingAgent().run(root)
    summary["steps"].append({"agent": ranking.agent, "message": ranking.message})

    packs = []
    db = get_database(root)
    with db.session() as session:
        rows = (
            session.query(JobRow, RankingRow)
            .join(RankingRow, RankingRow.job_id == JobRow.id)
            .filter(RankingRow.category == create_packs_for)
            .order_by(RankingRow.score.desc())
            .limit(max_packs)
            .all()
        )
        for job_row, _rank_row in rows:
            posting = JobPosting(
                source=job_row.source,
                company=job_row.company,
                title=job_row.title,
                location=job_row.location,
                remote_type=job_row.remote_type,
                url=job_row.url,
                description=job_row.description,
                external_id=job_row.external_id,
            )
            pack = ApplicationAgent().run(
                root,
                company=posting.company,
                title=posting.title,
                job_description=posting.description or "",
                url=posting.url,
            )
            packs.append(pack.data)
            if prepare_playwright and pack.data.get("folder_path"):
                from career_os.automation_bridge import prepare_session

                prepare_session(root, Path(pack.data["folder_path"]))

    summary["application_packs"] = packs
    summary["steps"].append({"agent": "application", "message": f"Created {len(packs)} packs"})

    portfolio = PortfolioAgent().run(root)
    summary["steps"].append({"agent": portfolio.agent, "message": portfolio.message})

    analytics = AnalyticsAgent().run(root)
    summary["steps"].append({"agent": analytics.agent, "message": analytics.message})

    apps_path = root / "generated" / "reports" / "dashboard.json"
    dashboard = {
        "applications": list_applications(root),
        "analytics": compute_analytics(root),
        "rankings_sample": ranking.data[:20] if isinstance(ranking.data, list) else [],
    }
    write_text(apps_path, json.dumps(dashboard, indent=2))
    summary["dashboard"] = str(apps_path)

    notify(
        root,
        subject="Career OS pipeline complete",
        body=json.dumps(
            {
                "packs": len(packs),
                "rankings": ranking.message,
                "dashboard": str(apps_path),
                "note": "Review packs and submit applications manually.",
            },
            indent=2,
        ),
    )
    summary["status"] = "awaiting_human_approval"
    out = root / "generated" / "reports" / "last_pipeline.json"
    write_text(out, json.dumps(summary, indent=2))
    log.info("Pipeline complete → %s", out)
    return summary
