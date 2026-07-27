"""Integration-ish tests for applications and portfolio export."""

from pathlib import Path

import pytest
from career_os.agents.registry import JobRankingAgent
from career_os.applications.manager import create_application_pack, list_applications
from career_os.jobs.discovery import discover_jobs
from career_os.jobs.models import JobPosting
from career_os.jobs.sources import StaticFixtureSource
from career_os.profile.export import export_website_content


@pytest.mark.integration
def test_export_and_application_pack() -> None:
    root = Path(__file__).resolve().parents[2]
    out = export_website_content(root)
    assert out.is_file()
    data = out.read_text(encoding="utf-8")
    assert "Arjun" in data

    meta = create_application_pack(
        root,
        company="Fixture Energy",
        title="CAE Intern",
        job_description="ANSYS Fluent thermal solar internship remote United States",
        url="https://example.com/jobs/1",
    )
    assert Path(meta["folder_path"]).is_dir()
    assert Path(meta["resume_tex"]).is_file()
    assert Path(meta["cover_tex"]).is_file()
    apps = list_applications(root)
    assert any(a["company"] == "Fixture Energy" for a in apps)


@pytest.mark.integration
def test_discover_fixture_and_rank() -> None:
    root = Path(__file__).resolve().parents[2]
    source = StaticFixtureSource(
        [
            JobPosting(
                source="fixture",
                company="DemoCorp",
                title="Mechanical Engineering Intern",
                location="Remote",
                remote_type="remote",
                description="SolidWorks ANSYS MATLAB energy systems Python",
                url="https://example.com/demo",
            )
        ]
    )
    jobs = discover_jobs(root, sources=[source], persist=True)
    assert len(jobs) == 1
    result = JobRankingAgent().run(root, jobs=jobs)
    assert result.ok
    assert result.data[0]["score"] >= 40
