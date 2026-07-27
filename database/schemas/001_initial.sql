-- Career OS initial schema (Phase 4+/8+)
-- Applied by migrations once job/application modules land.

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS schema_migrations (
    version TEXT PRIMARY KEY,
    applied_at TEXT NOT NULL DEFAULT (datetime('now'))
);

-- Jobs (Phase 4)
CREATE TABLE IF NOT EXISTS jobs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    external_id TEXT,
    source TEXT NOT NULL,
    company TEXT NOT NULL,
    title TEXT NOT NULL,
    location TEXT,
    remote_type TEXT,
    url TEXT,
    description TEXT,
    salary_text TEXT,
    posted_at TEXT,
    discovered_at TEXT NOT NULL DEFAULT (datetime('now')),
    raw_json TEXT,
    content_hash TEXT NOT NULL,
    UNIQUE(source, content_hash)
);

CREATE INDEX IF NOT EXISTS idx_jobs_company ON jobs(company);
CREATE INDEX IF NOT EXISTS idx_jobs_discovered ON jobs(discovered_at);

-- Rankings (Phase 5)
CREATE TABLE IF NOT EXISTS job_rankings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_id INTEGER NOT NULL REFERENCES jobs(id) ON DELETE CASCADE,
    category TEXT NOT NULL, -- perfect_fit | aspirational | underfit | overreach
    score REAL NOT NULL,
    reasons_json TEXT,
    skill_gaps_json TEXT,
    resume_strategy TEXT,
    ranked_at TEXT NOT NULL DEFAULT (datetime('now'))
);

-- Applications (Phase 8)
CREATE TABLE IF NOT EXISTS applications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_id INTEGER REFERENCES jobs(id) ON DELETE SET NULL,
    company TEXT NOT NULL,
    title TEXT NOT NULL,
    status TEXT NOT NULL, -- draft | waiting | interview | rejected | offer | withdrawn
    applied_at TEXT,
    updated_at TEXT NOT NULL DEFAULT (datetime('now')),
    resume_path TEXT,
    cover_letter_path TEXT,
    notes TEXT,
    folder_path TEXT
);

CREATE INDEX IF NOT EXISTS idx_applications_status ON applications(status);

-- Recruiters / networking CRM
CREATE TABLE IF NOT EXISTS recruiters (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    company TEXT,
    linkedin TEXT,
    email TEXT,
    last_contact TEXT,
    response TEXT,
    next_follow_up TEXT,
    notes TEXT,
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);
