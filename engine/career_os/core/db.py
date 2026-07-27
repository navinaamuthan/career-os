"""SQLite database access for Career OS."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from sqlalchemy import (
    Column,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    create_engine,
)
from sqlalchemy.orm import DeclarativeBase, Session, relationship, sessionmaker


def utc_now() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat()


class Base(DeclarativeBase):
    pass


class JobRow(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True)
    external_id = Column(String, nullable=True)
    source = Column(String, nullable=False)
    company = Column(String, nullable=False)
    title = Column(String, nullable=False)
    location = Column(String, nullable=True)
    remote_type = Column(String, nullable=True)
    url = Column(String, nullable=True)
    description = Column(Text, nullable=True)
    salary_text = Column(String, nullable=True)
    posted_at = Column(String, nullable=True)
    discovered_at = Column(String, nullable=False, default=utc_now)
    raw_json = Column(Text, nullable=True)
    content_hash = Column(String, nullable=False)

    rankings = relationship("RankingRow", back_populates="job", cascade="all, delete-orphan")
    applications = relationship("ApplicationRow", back_populates="job")


class RankingRow(Base):
    __tablename__ = "job_rankings"

    id = Column(Integer, primary_key=True)
    job_id = Column(Integer, ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False)
    category = Column(String, nullable=False)
    score = Column(Float, nullable=False)
    reasons_json = Column(Text, nullable=True)
    skill_gaps_json = Column(Text, nullable=True)
    resume_strategy = Column(Text, nullable=True)
    ranked_at = Column(String, nullable=False, default=utc_now)

    job = relationship("JobRow", back_populates="rankings")


class ApplicationRow(Base):
    __tablename__ = "applications"

    id = Column(Integer, primary_key=True)
    job_id = Column(Integer, ForeignKey("jobs.id", ondelete="SET NULL"), nullable=True)
    company = Column(String, nullable=False)
    title = Column(String, nullable=False)
    status = Column(String, nullable=False, default="draft")
    applied_at = Column(String, nullable=True)
    updated_at = Column(String, nullable=False, default=utc_now)
    resume_path = Column(String, nullable=True)
    cover_letter_path = Column(String, nullable=True)
    notes = Column(Text, nullable=True)
    folder_path = Column(String, nullable=True)

    job = relationship("JobRow", back_populates="applications")


class Database:
    def __init__(self, url: str | Path) -> None:
        if isinstance(url, Path):
            url = f"sqlite:///{url}"
        if url.startswith("sqlite:///"):
            db_path = Path(url.replace("sqlite:///", "", 1))
            if not db_path.is_absolute():
                db_path = Path.cwd() / db_path
            db_path.parent.mkdir(parents=True, exist_ok=True)
            url = f"sqlite:///{db_path}"
        self.engine = create_engine(url, future=True)
        self._session_factory = sessionmaker(self.engine, expire_on_commit=False)

    def create_all(self) -> None:
        Base.metadata.create_all(self.engine)

    def apply_sql_schema(self, schema_path: Path) -> None:
        sql = schema_path.read_text(encoding="utf-8")
        with self.engine.begin() as conn:
            for statement in sql.split(";"):
                stmt = statement.strip()
                if stmt:
                    conn.exec_driver_sql(stmt)

    def session(self) -> Session:
        return self._session_factory()


def dumps(data: Any) -> str:
    return json.dumps(data, ensure_ascii=False)


def loads(raw: str | None, default: Any = None) -> Any:
    if not raw:
        return default
    return json.loads(raw)


def get_database(root: Path | None = None, url: str | None = None) -> Database:
    root = root or Path.cwd()
    if url is None:
        url = f"sqlite:///{root / 'database' / 'career_os.db'}"
    db = Database(url)
    schema = root / "database" / "schemas" / "001_initial.sql"
    if schema.is_file():
        db.apply_sql_schema(schema)
    else:
        db.create_all()
    # Ensure folder_path column exists for older DBs created before Phase 8 expansion
    with db.engine.begin() as conn:
        cols = {row[1] for row in conn.exec_driver_sql("PRAGMA table_info(applications)")}
        if "folder_path" not in cols:
            conn.exec_driver_sql("ALTER TABLE applications ADD COLUMN folder_path TEXT")
    return db
