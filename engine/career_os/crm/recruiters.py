"""Recruiter / networking CRM."""

from __future__ import annotations

import json
from pathlib import Path

from sqlalchemy import Column, Integer, String, Text

from career_os.core.db import Base, get_database, utc_now
from career_os.core.text import write_text


class RecruiterRow(Base):
    __tablename__ = "recruiters"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    company = Column(String, nullable=True)
    linkedin = Column(String, nullable=True)
    email = Column(String, nullable=True)
    last_contact = Column(String, nullable=True)
    response = Column(String, nullable=True)  # none | replied | meeting | closed
    next_follow_up = Column(String, nullable=True)
    notes = Column(Text, nullable=True)
    updated_at = Column(String, nullable=False, default=utc_now)


def ensure_recruiters_table(root: Path) -> None:
    db = get_database(root)
    Base.metadata.create_all(db.engine, tables=[RecruiterRow.__table__])


def add_recruiter(
    root: Path,
    name: str,
    company: str | None = None,
    linkedin: str | None = None,
    email: str | None = None,
    notes: str | None = None,
) -> dict:
    ensure_recruiters_table(root)
    db = get_database(root)
    with db.session() as session:
        row = RecruiterRow(
            name=name,
            company=company,
            linkedin=linkedin,
            email=email,
            last_contact=None,
            response="none",
            next_follow_up=None,
            notes=notes,
            updated_at=utc_now(),
        )
        session.add(row)
        session.commit()
        session.refresh(row)
        return _to_dict(row)


def touch_recruiter(
    root: Path,
    recruiter_id: int,
    response: str | None = None,
    next_follow_up: str | None = None,
    notes: str | None = None,
) -> dict:
    ensure_recruiters_table(root)
    db = get_database(root)
    with db.session() as session:
        row = session.get(RecruiterRow, recruiter_id)
        if not row:
            raise ValueError(f"Recruiter {recruiter_id} not found")
        row.last_contact = utc_now()
        if response:
            row.response = response
        if next_follow_up:
            row.next_follow_up = next_follow_up
        if notes:
            row.notes = notes
        row.updated_at = utc_now()
        session.commit()
        session.refresh(row)
        return _to_dict(row)


def list_recruiters(root: Path) -> list[dict]:
    ensure_recruiters_table(root)
    db = get_database(root)
    with db.session() as session:
        rows = session.query(RecruiterRow).order_by(RecruiterRow.updated_at.desc()).all()
        return [_to_dict(r) for r in rows]


def export_recruiters(root: Path) -> Path:
    data = list_recruiters(root)
    path = root / "generated" / "reports" / "recruiters.json"
    return write_text(path, json.dumps(data, indent=2))


def _to_dict(row: RecruiterRow) -> dict:
    return {
        "id": row.id,
        "name": row.name,
        "company": row.company,
        "linkedin": row.linkedin,
        "email": row.email,
        "last_contact": row.last_contact,
        "response": row.response,
        "next_follow_up": row.next_follow_up,
        "notes": row.notes,
        "updated_at": row.updated_at,
    }
