# Architecture

## Design Goals

1. **Maintainability** — clear module boundaries; no god-objects
2. **Modularity** — engine reusable; profile swappable
3. **Scalability** — SQLite today; schema ready for Postgres later
4. **AI automation** — specialized agents with fixed I/O contracts
5. **Stateless AI sessions** — project memory lives in markdown + code, not chat history

## Three-Layer Model

```
┌─────────────────────────────────────────────────────────┐
│  profile/     Arjun's facts (YAML, media, preferences)  │
└───────────────────────────┬─────────────────────────────┘
                            │ read-only for engine
┌───────────────────────────▼─────────────────────────────┐
│  engine/      career_os Python package                   │
│  core · profile · jobs · ranking · resume · cover        │
│  applications · analytics · agents · orchestration       │
└───────────────────────────┬─────────────────────────────┘
                            │ write
┌───────────────────────────▼─────────────────────────────┐
│  generated/   resumes · cover letters · reports · packs  │
└─────────────────────────────────────────────────────────┘
```

Interfaces:

- `website/` and `dashboard/` consume **JSON exported from profile + database**, never hardcode facts.
- `automation/` drives browsers using generated artifacts + application records.
- `database/` stores jobs, applications, rankings, and run logs.

## Package Map (`engine/career_os`)

| Module | Responsibility | Phase |
|--------|----------------|-------|
| `core` | Config, logging, paths, errors, CLI entry | 0 |
| `profile` | Load/validate/export master profile | 1 |
| `resume` | Knowledge base + LaTeX/PDF generation | 2, 6 |
| `jobs` | Discovery, normalize, dedupe | 4 |
| `ranking` | Fit scoring + strategy advice | 5 |
| `cover` | Cover letter generation | 7 |
| `applications` | Application lifecycle CRUD | 8 |
| `analytics` | Metrics & reports | 11 |
| `agents` | Specialized agent wrappers | 12 |
| `orchestration` | Scheduler pipelines | 13 |
| `notifications` | User alerts | 13 |

## Data Stores

| Store | Location | Contents |
|-------|----------|----------|
| Master profile | `profile/master_profile.yaml` | Source of truth |
| Preferences | `profile/preferences.yaml` | Job search prefs |
| Resume rules | `config/resume_rules.yaml` | Formatting/ATS rules |
| SQLite | `database/career_os.db` | Jobs, apps, rankings |
| Secrets | `.env` (local only) | API keys, credentials |

## Configuration Cascade

```
defaults (engine/career_os/core/defaults.py)
  ← config/*.yaml
  ← profile/preferences.yaml
  ← environment variables / .env
```

## AI Policy

- Agents receive **structured inputs** and emit **structured outputs**.
- Every generation path is grounded in `master_profile.yaml`.
- Fabrication is a hard failure, not a soft warning.
- Local models (Ollama) are optional; cloud LLM APIs are optional — both behind one provider interface.

## Deployment Topology (target)

| Component | Runtime | Deploy |
|-----------|---------|--------|
| Engine CLI / schedulers | Local macOS (primary) | GitHub Actions for tests |
| Portfolio website | Next.js | Vercel |
| Dashboard | Local or static export | TBD |
| Database | Local SQLite file | Backed up via scripts |

## Non-Goals (Phase 0–5)

- Fully automatic application submission
- Scraping that violates ToS without explicit product-owner approval
- Storing LinkedIn passwords in git (`.env` only, optional feature)

## Extensibility

To support another person: copy `profile/` template, fill YAML, point `.env`, run engine. No engine fork required.
