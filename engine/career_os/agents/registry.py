"""Specialized agents with fixed responsibilities (Phase 12)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from career_os.analytics.reports import compute_analytics, write_weekly_report
from career_os.applications.manager import create_application_pack
from career_os.core.db import JobRow, RankingRow, dumps, get_database, utc_now
from career_os.cover.generator import generate_cover_letter
from career_os.jobs.discovery import discover_jobs
from career_os.jobs.models import JobPosting
from career_os.profile.export import export_website_content
from career_os.profile.loader import load_master_profile
from career_os.ranking.engine import rank_job
from career_os.resume.generator import generate_resume


@dataclass
class AgentResult:
    agent: str
    ok: bool
    data: Any
    message: str = ""


class ProfileAgent:
    name = "profile"

    def run(self, root: Path) -> AgentResult:
        profile = load_master_profile(root / "profile" / "master_profile.yaml")
        return AgentResult(self.name, True, profile.model_dump(mode="json"), "Profile loaded")


class JobSearchAgent:
    name = "job_search"

    def run(self, root: Path, persist: bool = True) -> AgentResult:
        jobs = discover_jobs(root, persist=persist)
        return AgentResult(
            self.name,
            True,
            [
                {
                    "source": j.source,
                    "company": j.company,
                    "title": j.title,
                    "url": j.url,
                    "location": j.location,
                }
                for j in jobs
            ],
            f"Discovered {len(jobs)} jobs",
        )


class JobRankingAgent:
    name = "job_ranking"

    def run(self, root: Path, jobs: list[JobPosting] | None = None) -> AgentResult:
        profile = load_master_profile(root / "profile" / "master_profile.yaml")
        db = get_database(root)
        results: list[dict] = []

        with db.session() as session:
            if jobs is None:
                rows = session.query(JobRow).order_by(JobRow.discovered_at.desc()).limit(100).all()
                work: list[tuple[int | None, JobPosting]] = [
                    (
                        r.id,
                        JobPosting(
                            source=r.source,
                            company=r.company,
                            title=r.title,
                            location=r.location,
                            remote_type=r.remote_type,
                            url=r.url,
                            description=r.description,
                            salary_text=r.salary_text,
                            external_id=r.external_id,
                        ),
                    )
                    for r in rows
                ]
            else:
                work = [(None, j) for j in jobs]

            for job_id, job in work:
                result = rank_job(profile, job, root=root)
                results.append(
                    {
                        "job_id": job_id,
                        "company": job.company,
                        "title": job.title,
                        "category": result.category.value,
                        "score": result.score,
                        "reasons": result.reasons,
                        "skill_gaps": result.skill_gaps,
                        "resume_strategy": result.resume_strategy,
                    }
                )
                if job_id is not None:
                    session.add(
                        RankingRow(
                            job_id=job_id,
                            category=result.category.value,
                            score=result.score,
                            reasons_json=dumps(result.reasons),
                            skill_gaps_json=dumps(result.skill_gaps),
                            resume_strategy=result.resume_strategy,
                            ranked_at=utc_now(),
                        )
                    )
            session.commit()
        return AgentResult(self.name, True, results, f"Ranked {len(results)} jobs")


class ResumeAgent:
    name = "resume"

    def run(
        self,
        root: Path,
        company: str = "general",
        role: str = "resume",
        job_description: str = "",
    ) -> AgentResult:
        profile = load_master_profile(root / "profile" / "master_profile.yaml")
        paths = generate_resume(
            profile, root, job_description=job_description, company=company, role=role
        )
        return AgentResult(self.name, True, {k: str(v) if v else None for k, v in paths.items()})


class CoverLetterAgent:
    name = "cover"

    def run(
        self,
        root: Path,
        company: str,
        role: str,
        job_description: str = "",
    ) -> AgentResult:
        profile = load_master_profile(root / "profile" / "master_profile.yaml")
        paths = generate_cover_letter(
            profile, root, company=company, role=role, job_description=job_description
        )
        return AgentResult(self.name, True, {k: str(v) if v else None for k, v in paths.items()})


class PortfolioAgent:
    name = "portfolio"

    def run(self, root: Path) -> AgentResult:
        path = export_website_content(root)
        return AgentResult(self.name, True, {"profile_json": str(path)}, "Website JSON exported")


class ApplicationAgent:
    name = "application"

    def run(
        self,
        root: Path,
        company: str,
        title: str,
        job_description: str = "",
        url: str | None = None,
    ) -> AgentResult:
        meta = create_application_pack(
            root, company=company, title=title, job_description=job_description, url=url
        )
        return AgentResult(self.name, True, meta, "Application pack created")


class AnalyticsAgent:
    name = "analytics"

    def run(self, root: Path) -> AgentResult:
        report = compute_analytics(root)
        path = write_weekly_report(root)
        return AgentResult(
            self.name, True, {"report": report, "path": str(path)}, "Analytics updated"
        )


AGENTS = {
    ProfileAgent.name: ProfileAgent,
    JobSearchAgent.name: JobSearchAgent,
    JobRankingAgent.name: JobRankingAgent,
    ResumeAgent.name: ResumeAgent,
    CoverLetterAgent.name: CoverLetterAgent,
    PortfolioAgent.name: PortfolioAgent,
    ApplicationAgent.name: ApplicationAgent,
    AnalyticsAgent.name: AnalyticsAgent,
}
