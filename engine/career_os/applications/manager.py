"""Application lifecycle manager with interview stages."""

from __future__ import annotations

import json
from pathlib import Path

from career_os.core.db import ApplicationRow, Database, get_database, utc_now
from career_os.core.text import slugify, write_text
from career_os.cover.generator import generate_cover_letter
from career_os.jobs.models import JobPosting
from career_os.profile.loader import load_master_profile
from career_os.resume.generator import generate_resume

# Full interview funnel (also accepts legacy aliases)
VALID_STAGES = {
    "draft",
    "applied",
    "waiting",  # legacy alias of applied
    "oa",
    "recruiter_screen",
    "technical",
    "hiring_manager",
    "panel",
    "final",
    "offer",
    "rejected",
    "withdrawn",
    "interview",  # legacy coarse stage
}

STAGE_ALIASES = {
    "waiting": "applied",
    "interview": "technical",
}


def normalize_stage(stage: str) -> str:
    stage = STAGE_ALIASES.get(stage, stage)
    if stage not in VALID_STAGES:
        raise ValueError(f"Invalid stage {stage}; expected one of {sorted(VALID_STAGES)}")
    return stage


def create_application_pack(
    root: Path,
    company: str,
    title: str,
    job_description: str = "",
    job_id: int | None = None,
    url: str | None = None,
    db: Database | None = None,
) -> dict:
    profile = load_master_profile(root / "profile" / "master_profile.yaml")
    resume = generate_resume(
        profile,
        root,
        job_description=job_description,
        company=company,
        role=title,
        compile_to_pdf=True,
    )
    cover = generate_cover_letter(
        profile,
        root,
        company=company,
        role=title,
        job_description=job_description,
        compile_to_pdf=True,
    )
    folder = root / "generated" / "applications" / slugify(f"{company}-{title}-{utc_now()[:10]}")
    folder.mkdir(parents=True, exist_ok=True)
    meta = {
        "company": company,
        "title": title,
        "url": url,
        "job_id": job_id,
        "created_at": utc_now(),
        "resume_tex": str(resume["tex"]),
        "resume_pdf": str(resume["pdf"]) if resume["pdf"] else None,
        "resume_explanation": str(resume.get("explanation")) if resume.get("explanation") else None,
        "cover_tex": str(cover["tex"]),
        "cover_pdf": str(cover["pdf"]) if cover["pdf"] else None,
        "status": "draft",
        "stage": "draft",
        "folder_path": str(folder),
    }
    write_text(folder / "meta.json", json.dumps(meta, indent=2))
    write_text(folder / "job_description.txt", job_description or "")

    db = db or get_database(root)
    with db.session() as session:
        row = ApplicationRow(
            job_id=job_id,
            company=company,
            title=title,
            status="draft",
            updated_at=utc_now(),
            resume_path=str(resume["pdf"] or resume["tex"]),
            cover_letter_path=str(cover["pdf"] or cover["tex"]),
            folder_path=str(folder),
            notes=url,
        )
        session.add(row)
        session.commit()
        session.refresh(row)
        app_id = row.id

    meta["application_id"] = app_id
    write_text(folder / "meta.json", json.dumps(meta, indent=2))
    return meta


def update_status(
    root: Path,
    application_id: int,
    status: str,
    notes: str | None = None,
) -> None:
    stage = normalize_stage(status)
    db = get_database(root)
    with db.session() as session:
        row = session.get(ApplicationRow, application_id)
        if not row:
            raise ValueError(f"Application {application_id} not found")
        row.status = stage
        row.updated_at = utc_now()
        if stage in {"applied", "oa", "recruiter_screen"} and not row.applied_at:
            row.applied_at = utc_now()
        if notes:
            row.notes = notes
        session.commit()


def list_applications(
    root: Path,
    status: str | None = None,
) -> list[dict]:
    db = get_database(root)
    with db.session() as session:
        q = session.query(ApplicationRow).order_by(ApplicationRow.updated_at.desc())
        if status:
            q = q.filter_by(status=normalize_stage(status))
        rows = q.all()
        return [
            {
                "id": r.id,
                "company": r.company,
                "title": r.title,
                "status": r.status,
                "stage": r.status,
                "applied_at": r.applied_at,
                "updated_at": r.updated_at,
                "resume_path": r.resume_path,
                "cover_letter_path": r.cover_letter_path,
                "folder_path": r.folder_path,
                "notes": r.notes,
            }
            for r in rows
        ]


def create_pack_from_posting(root: Path, job: JobPosting, job_id: int | None = None) -> dict:
    return create_application_pack(
        root,
        company=job.company,
        title=job.title,
        job_description=job.description or "",
        job_id=job_id,
        url=job.url,
    )


def funnel_stats(root: Path) -> dict:
    apps = list_applications(root)
    from collections import Counter

    counts = Counter(a["stage"] for a in apps)
    order = [
        "draft",
        "applied",
        "oa",
        "recruiter_screen",
        "technical",
        "hiring_manager",
        "panel",
        "final",
        "offer",
        "rejected",
        "withdrawn",
    ]
    return {stage: counts.get(stage, 0) for stage in order}
