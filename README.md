# Career OS

Autonomous **Career Operating System** for structured profiles, job discovery, ranking, ATS resumes/cover letters, portfolio sync, application tracking, recruiter CRM, and human-in-the-loop apply assist.

> Designed so another person (or AI coding tool) can clone the repo and run it **without prior chat history** — the repository is the source of truth.

---

## What it does

| Capability | How |
|------------|-----|
| Master profile | `profile/master_profile.yaml` (YAML source of truth) |
| Skills ontology | `config/skills_ontology.yaml` — CFD↔Fluent-style matching |
| Resume variants | `config/resume_variants.yaml` — mechanical/research/energy/… |
| Company intelligence | `companies/*.yaml` — public facts for cover letters |
| Job discovery | Greenhouse / Lever / Ashby / RemoteOK (+ disabled stubs) |
| Ranking | Fit score + ontology + active search mode thresholds |
| Resume / cover | Deterministic LaTeX generation (never fabricates) |
| Resume explainability | Companion `.explanation.md` / `.json` per resume |
| Applications + interview funnel | draft → applied → OA → screens → offer/rejected |
| Recruiter CRM | Networking contacts + follow-ups |
| Skill gap tracker | Aggregated % of missing skills across ranked JDs |
| Search modes | internship / full_time / research / phd / startup / big_tech |
| Portfolio | Next.js site + project/publication pages + OG image + RSS |
| Orchestration | `career-os run pipeline` |
| Safety | **Never auto-submits** applications |

Architecture:

```
engine/     reusable software
profile/    personal data only (swap this for another person)
generated/  outputs (gitignored contents)
companies/  company intelligence YAML
website/    Next.js portfolio (JSON-driven)
```

---

## Prerequisites

- **macOS or Linux** (primary); Windows via WSL recommended
- **Python 3.12+**
- **Node.js 20+ or 22+** and **npm** (for website)
- Optional: **TeX Live** (`pdflatex`) for PDF resumes
- Optional: **Docker**
- Optional: API keys in `.env` for LLM features (not required)

---

## Quick start (another person downloading this repo)

### 1. Clone

```bash
git clone https://github.com/navinaamuthan/career-os.git
cd career-os
```

### 2. Python environment

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -U pip
pip install -e ".[dev]"
```

Or:

```bash
./scripts/bootstrap.sh
```

### 3. Secrets (never commit `.env`)

```bash
cp .env.example .env
# Edit .env only if you want OpenAI/Anthropic/Ollama, SMTP, GitHub token, etc.
```

### 4. Validate installation

```bash
career-os doctor
career-os profile validate
pytest -q
```

### 5. Demo pipeline (offline)

```bash
career-os mode set internship
career-os jobs seed-demo
career-os run pipeline --max-packs 3
career-os analytics report
career-os analytics gaps
career-os apps funnel
```

Outputs appear under:

- `generated/resumes/` (+ `*.explanation.md`)
- `generated/cover_letters/`
- `generated/applications/`
- `generated/reports/`
- `database/career_os.db`

### 6. Portfolio website

```bash
career-os portfolio sync
cd website
npm install
npm run dev
```

Open http://localhost:3000 — also `/projects`, `/publications`, `/feed.xml`.

### 7. Live job discovery (optional)

Edit `config/job_sources.yaml`:

```yaml
greenhouse_boards: ["some-company-token"]
lever_companies: ["some-slug"]
ashby_boards: ["some-board"]
```

Then:

```bash
career-os jobs discover
career-os rank all
```

LinkedIn / Indeed / Workday stay **disabled** until explicitly approved (ToS/credentials).

---

## Using it for a different person

1. Replace `profile/master_profile.yaml` and `profile/preferences.yaml`
2. Clear or ignore `generated/` and `database/career_os.db`
3. Add/adjust `companies/*.yaml` as needed
4. Keep `engine/` unchanged

**Do not invent** experience, metrics, or credentials. Fill only real facts.

---

## Day-to-day CLI reference

```bash
# Profile & portfolio
career-os profile validate
career-os portfolio sync

# Modes (updates preferences/keywords/thresholds)
career-os mode list
career-os mode set internship|full_time|research|phd|startup|big_tech
career-os mode show

# Jobs
career-os jobs seed-demo
career-os jobs discover
career-os rank all

# Documents
career-os resume generate --company Acme --role Intern
career-os cover generate Acme Intern
# Read: generated/resumes/*.explanation.md

# Applications (interview stages)
career-os apps create Acme "ME Intern" --url https://...
career-os apps list
career-os apps status 1 applied|oa|recruiter_screen|technical|hiring_manager|panel|final|offer|rejected
career-os apps funnel
career-os apps assist generated/applications/<folder>

# CRM
career-os crm add "Jane Recruiter" --company Acme --linkedin https://...
career-os crm list
career-os crm touch 1 --response replied --next-follow-up 2026-08-01

# Companies & analytics
career-os companies list
career-os companies show tesla
career-os analytics report
career-os analytics gaps

# Full pipeline
career-os run pipeline --max-packs 3
```

Interview stages:

`draft → applied → oa → recruiter_screen → technical → hiring_manager → panel → final → offer / rejected / withdrawn`

---

## Important data files (edit these, not templates)

| File | Purpose |
|------|---------|
| `profile/master_profile.yaml` | All personal/career facts |
| `profile/preferences.yaml` | Search prefs (also updated by modes) |
| `profile/PROFILE_TODO.md` | Open profile questions |
| `config/skills_ontology.yaml` | Skill relationships |
| `config/resume_variants.yaml` | Emphasis profiles |
| `config/resume_rules.yaml` | ATS / page rules |
| `config/modes.yaml` | Search modes |
| `config/job_sources.yaml` | Board tokens |
| `companies/*.yaml` | Company intelligence |

Changing the master profile and running `career-os portfolio sync` + regenerating docs propagates to resumes, cover letters, website, and analytics — **no hardcoded biography in templates**.

---

## Safety rules

1. **Never fabricate** facts not in the profile / company YAML.
2. **Never auto-submit** applications — Playwright pauses for human Submit.
3. **Never commit** `.env`, DB files, or generated PDFs/secrets.
4. Prefer public APIs; enable ToS-sensitive scrapers only with explicit approval.

---

## Deploy notes

- **Website:** connect `website/` to Vercel (or `npm run build && npm start`)
- **CI:** `.github/workflows/ci.yml` runs ruff + pytest
- **Docker:** `docker compose up --build` for engine doctor/smoke

---

## Project memory (for AI / humans resuming work)

Read in order:

1. `CURRENT_STATE.md`
2. `NEXT_TASK.md`
3. `DECISIONS.md`
4. `ARCHITECTURE.md`
5. `ROADMAP.md`
6. `IMPLEMENTATION_GUIDE.md`

---

## License

MIT (see `LICENSE`).
