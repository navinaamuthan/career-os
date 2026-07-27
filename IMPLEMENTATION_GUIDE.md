# Implementation Guide

How any AI coding agent (or human) continues this project without prior chat history.

## Before Writing Code

1. Read `CURRENT_STATE.md`, `NEXT_TASK.md`, `DECISIONS.md`.
2. Confirm the next task matches `NEXT_TASK.md`.
3. If user-specific info is required and missing from `profile/` or `DECISIONS.md`:
   - **Stop** implementing that feature.
   - Ask focused questions.
   - Validate answers.
   - Store them in structured files.
   - Then continue.
4. Never invent profile facts, metrics, or credentials.

## After Completing a Feature

1. Add/update tests under `tests/`.
2. Update:
   - `CURRENT_STATE.md` (completed / in progress / known issues)
   - `NEXT_TASK.md` (exactly one next task)
   - `DECISIONS.md` (if a new decision was made)
   - `ROADMAP.md` phase checkboxes if a phase completes
3. Run `pytest` and relevant linters.
4. Do not commit unless the product owner asks.

## Coding Standards

### Python (`engine/`)

- Package name: `career_os`
- Python ≥ 3.12
- Type hints on public APIs
- `pydantic` models for profile/job schemas
- Structured logging via `career_os.core.logging`
- No silent `except:` — catch specific exceptions
- CLI via `typer` or `click` (see decisions)

### Profile data

- YAML for humans; validated by Pydantic
- Media in `profile/media/` and `profile/assets/`
- Engine never writes to `profile/` except via explicit `profile` CLI commands

### Generated artifacts

- Always written under `generated/`
- Filenames include company/role/date slugs when applicable
- Never commit PDF/TEX outputs (gitignored)

### Website / Dashboard

- TypeScript strict mode
- Content from JSON/YAML export — no hardcoded biography
- Prefer App Router + Tailwind when Phase 3 starts

### Secrets

- Read from environment / `.env`
- Document every new secret in `.env.example`
- Never log secret values

## Testing Rules

- Unit tests for schemas, ranking math, dedupe, path helpers
- Integration tests for CLI + SQLite with fixtures
- Agent tests use recorded fixtures — no live API calls in CI by default
- Playwright tests are opt-in (`pytest -m browser`)

## Scraping / Automation Ethics

- Prefer official APIs and public job board feeds when available
- Product owner must approve any ToS-sensitive scraper before enablement
- Application submission is **assisted only** — never auto-click Submit

## Definition of Done

A task is done when:

1. Code matches architecture boundaries
2. Tests cover the happy path + one failure path
3. Docs (`CURRENT_STATE`, `NEXT_TASK`) updated
4. No secrets committed
5. Feature can be explained from files alone
