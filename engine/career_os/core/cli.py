"""Career OS command-line interface."""

from __future__ import annotations

import json
from pathlib import Path

import typer
from rich import print

from career_os import __version__
from career_os.core.config import get_settings
from career_os.core.logging import setup_logging
from career_os.core.paths import ProjectPaths

app = typer.Typer(
    name="career-os",
    help="Autonomous Career Operating System",
    no_args_is_help=True,
)
profile_app = typer.Typer(help="Master profile commands")
jobs_app = typer.Typer(help="Job discovery")
rank_app = typer.Typer(help="Job ranking")
resume_app = typer.Typer(help="Resume generation")
cover_app = typer.Typer(help="Cover letter generation")
apps_app = typer.Typer(help="Application manager")
analytics_app = typer.Typer(help="Analytics")
portfolio_app = typer.Typer(help="Portfolio sync")
agent_app = typer.Typer(help="Specialized agents")
orch_app = typer.Typer(help="Orchestration")

app.add_typer(profile_app, name="profile")
app.add_typer(jobs_app, name="jobs")
app.add_typer(rank_app, name="rank")
app.add_typer(resume_app, name="resume")
app.add_typer(cover_app, name="cover")
app.add_typer(apps_app, name="apps")
app.add_typer(analytics_app, name="analytics")
app.add_typer(portfolio_app, name="portfolio")
app.add_typer(agent_app, name="agent")
app.add_typer(orch_app, name="run")

PATH_OPTION = typer.Option(None, "--path", help="Override master_profile.yaml path")
JD_OPTION = typer.Option(None, "--jd", help="Job description text file")


def _root() -> Path:
    return ProjectPaths.from_cwd().root


@app.callback()
def main(
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Debug logging"),
) -> None:
    settings = get_settings()
    level = "DEBUG" if verbose else settings.career_os_log_level
    paths = ProjectPaths.from_cwd()
    setup_logging(level=level, log_file=paths.logs / "career_os.log")


@app.command("version")
def version() -> None:
    """Print package version."""
    print(f"career-os {__version__}")


@app.command("doctor")
def doctor() -> None:
    """Check project layout and configuration health."""
    paths = ProjectPaths.from_cwd()
    settings = get_settings()
    checks = {
        "project_root": paths.root.exists(),
        "engine_package": (paths.engine / "career_os").is_dir(),
        "profile_dir": paths.profile.is_dir(),
        "generated_dir": paths.generated.is_dir(),
        "database_dir": paths.database.is_dir(),
        "config_dir": paths.config.is_dir(),
        "env_example": (paths.root / ".env.example").is_file(),
        "master_profile": paths.master_profile.is_file(),
        "preferences": paths.preferences.is_file(),
        "resume_template": (paths.templates / "resume" / "resume_template.tex").is_file(),
        "website_dir": (paths.root / "website").is_dir(),
    }
    print("[bold]Career OS doctor[/bold]")
    for name, ok in checks.items():
        mark = "[green]OK[/green]" if ok else "[yellow]MISSING[/yellow]"
        print(f"  {mark}  {name}")
    print(f"\nEnv: {settings.career_os_env} | LLM provider: {settings.career_os_llm_provider}")


@profile_app.command("status")
def profile_status() -> None:
    paths = ProjectPaths.from_cwd()
    print(
        json.dumps(
            {
                "master_profile": str(paths.master_profile),
                "exists": paths.master_profile.is_file(),
                "preferences_exists": paths.preferences.is_file(),
            },
            indent=2,
        )
    )


@profile_app.command("validate")
def profile_validate(path: Path | None = PATH_OPTION) -> None:
    from career_os.profile.loader import load_master_profile

    paths = ProjectPaths.from_cwd()
    target = path or paths.master_profile
    if not target.is_file():
        print(f"[red]Profile not found:[/red] {target}")
        raise typer.Exit(code=1)
    profile = load_master_profile(target)
    print(f"[green]Valid profile:[/green] {profile.personal.full_name}")


@profile_app.command("export")
def profile_export() -> None:
    from career_os.profile.export import export_website_content

    out = export_website_content(_root())
    print(f"[green]Exported[/green] {out}")


@jobs_app.command("discover")
def jobs_discover(
    persist: bool = typer.Option(True, help="Save to SQLite"),
) -> None:
    from career_os.jobs.discovery import discover_jobs

    jobs = discover_jobs(_root(), persist=persist)
    print(f"[green]Discovered {len(jobs)} jobs[/green]")
    for job in jobs[:20]:
        print(f"- [{job.source}] {job.company} — {job.title}")


@jobs_app.command("seed-demo")
def jobs_seed_demo() -> None:
    """Insert demo postings for offline pipeline testing."""
    from career_os.jobs.discovery import discover_jobs
    from career_os.jobs.models import JobPosting
    from career_os.jobs.sources import StaticFixtureSource

    source = StaticFixtureSource(
        [
            JobPosting(
                source="fixture",
                company="Demo Energy Systems",
                title="Mechanical Engineering Intern",
                location="Remote, United States",
                remote_type="remote",
                description=(
                    "Internship using ANSYS Fluent, SolidWorks, MATLAB, and Python "
                    "for thermal and energy systems optimization."
                ),
                url="https://example.com/jobs/me-intern",
            ),
            JobPosting(
                source="fixture",
                company="Demo Aero",
                title="CAE Simulation Intern",
                location="College Station, TX",
                description="CFD FEA aerodynamic simulation ANSYS wing design internship",
                url="https://example.com/jobs/cae-intern",
            ),
            JobPosting(
                source="fixture",
                company="Demo Corp",
                title="Senior Director of Engineering",
                description="20+ years leadership required",
                url="https://example.com/jobs/director",
            ),
        ]
    )
    jobs = discover_jobs(_root(), sources=[source], persist=True)
    print(f"[green]Seeded {len(jobs)} demo jobs[/green]")


@rank_app.command("all")
def rank_all() -> None:
    from career_os.agents.registry import JobRankingAgent

    result = JobRankingAgent().run(_root())
    print(result.message)
    for row in (result.data or [])[:20]:
        print(
            f"- {row['score']:5.1f} {row['category']:12} {row['company']} — {row['title']}"
        )


@resume_app.command("generate")
def resume_generate(
    company: str = "general",
    role: str = "resume",
    jd_file: Path | None = JD_OPTION,
) -> None:
    from career_os.agents.registry import ResumeAgent

    jd = jd_file.read_text(encoding="utf-8") if jd_file else ""
    result = ResumeAgent().run(_root(), company=company, role=role, job_description=jd)
    print(json.dumps(result.data, indent=2))


@cover_app.command("generate")
def cover_generate(
    company: str,
    role: str,
    jd_file: Path | None = JD_OPTION,
) -> None:
    from career_os.agents.registry import CoverLetterAgent

    jd = jd_file.read_text(encoding="utf-8") if jd_file else ""
    result = CoverLetterAgent().run(_root(), company=company, role=role, job_description=jd)
    print(json.dumps(result.data, indent=2))


@apps_app.command("create")
def apps_create(
    company: str,
    title: str,
    jd_file: Path | None = JD_OPTION,
    url: str | None = None,
) -> None:
    from career_os.applications.manager import create_application_pack

    jd = jd_file.read_text(encoding="utf-8") if jd_file else ""
    meta = create_application_pack(
        _root(), company=company, title=title, job_description=jd, url=url
    )
    print(json.dumps(meta, indent=2))


@apps_app.command("list")
def apps_list(status: str | None = None) -> None:
    from career_os.applications.manager import list_applications

    print(json.dumps(list_applications(_root(), status=status), indent=2))


@apps_app.command("status")
def apps_status(application_id: int, status: str) -> None:
    from career_os.applications.manager import update_status

    update_status(_root(), application_id, status)
    print(f"[green]Updated[/green] application {application_id} → {status}")


@apps_app.command("assist")
def apps_assist(
    folder: Path,
    headless: bool = False,
) -> None:
    from career_os.automation_bridge import prepare_session

    path = prepare_session(_root(), folder, headless=headless)
    print(f"[yellow]Playwright session prepared (never auto-submits):[/yellow] {path}")


@analytics_app.command("report")
def analytics_report() -> None:
    from career_os.analytics.reports import compute_analytics, write_weekly_report
    from career_os.analytics.skill_gaps import aggregate_skill_gaps
    from career_os.applications.manager import funnel_stats

    report = compute_analytics(_root())
    report["funnel"] = funnel_stats(_root())
    gaps = aggregate_skill_gaps(_root())
    report["skill_gaps_top"] = gaps.get("gaps", [])[:10]
    path = write_weekly_report(_root())
    print(json.dumps(report, indent=2))
    print(f"[green]Wrote[/green] {path}")


@analytics_app.command("gaps")
def analytics_gaps() -> None:
    from career_os.analytics.skill_gaps import aggregate_skill_gaps

    print(json.dumps(aggregate_skill_gaps(_root()), indent=2))


mode_app = typer.Typer(help="Search mode profiles")
crm_app = typer.Typer(help="Recruiter CRM")
companies_app = typer.Typer(help="Company intelligence")
app.add_typer(mode_app, name="mode")
app.add_typer(crm_app, name="crm")
app.add_typer(companies_app, name="companies")


@mode_app.command("list")
def mode_list() -> None:
    from career_os.core.modes import load_modes

    data = load_modes(_root())
    active = data.get("active")
    for name in (data.get("modes") or {}):
        mark = "*" if name == active else " "
        print(f"{mark} {name}")


@mode_app.command("set")
def mode_set(name: str) -> None:
    from career_os.core.modes import set_active_mode

    set_active_mode(_root(), name)
    print(f"[green]Active mode:[/green] {name}")


@mode_app.command("show")
def mode_show() -> None:
    from career_os.core.modes import get_active_mode

    name, cfg = get_active_mode(_root())
    print(json.dumps({"active": name, "config": cfg}, indent=2))


@crm_app.command("add")
def crm_add(
    name: str,
    company: str | None = None,
    linkedin: str | None = None,
    email: str | None = None,
) -> None:
    from career_os.crm.recruiters import add_recruiter

    print(json.dumps(add_recruiter(_root(), name, company, linkedin, email), indent=2))


@crm_app.command("list")
def crm_list() -> None:
    from career_os.crm.recruiters import list_recruiters

    print(json.dumps(list_recruiters(_root()), indent=2))


@crm_app.command("touch")
def crm_touch(
    recruiter_id: int,
    response: str | None = None,
    next_follow_up: str | None = None,
    notes: str | None = None,
) -> None:
    from career_os.crm.recruiters import touch_recruiter

    print(
        json.dumps(
            touch_recruiter(_root(), recruiter_id, response, next_follow_up, notes),
            indent=2,
        )
    )


@companies_app.command("list")
def companies_list() -> None:
    from career_os.companies.intel import list_companies

    for c in list_companies(_root()):
        print(f"- {c}")


@companies_app.command("show")
def companies_show(name: str) -> None:
    from career_os.companies.intel import load_company

    data = load_company(_root(), name)
    if not data:
        print(f"[red]No company file for[/red] {name}")
        raise typer.Exit(1)
    print(json.dumps(data, indent=2))


@apps_app.command("funnel")
def apps_funnel() -> None:
    from career_os.applications.manager import funnel_stats

    print(json.dumps(funnel_stats(_root()), indent=2))


@portfolio_app.command("sync")
def portfolio_sync() -> None:
    from career_os.profile.export import export_website_content

    out = export_website_content(_root())
    print(f"[green]Synced website JSON:[/green] {out}")
    print("Also refreshed project/publication pages + public/feed.xml")
    print("Run `npm run build` in website/ (and deploy) to publish.")


@agent_app.command("list")
def agent_list() -> None:
    from career_os.agents.registry import AGENTS

    for name in AGENTS:
        print(f"- {name}")


@orch_app.command("pipeline")
def run_pipeline_cmd(
    max_packs: int = 3,
    category: str = "perfect_fit",
) -> None:
    from career_os.orchestration.pipeline import run_pipeline

    summary = run_pipeline(_root(), create_packs_for=category, max_packs=max_packs)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    app()
