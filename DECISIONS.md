# Decisions Log

Format: date · decision · status · rationale.

Statuses: `provisional` (assumed until confirmed) · `accepted` · `rejected` · `superseded`

---

## D-001 · Repository name

- **Date:** 2026-07-27
- **Status:** accepted
- **Decision:** GitHub repo `navinaamuthan/career-os` — https://github.com/navinaamuthan/career-os
- **Rationale:** Product owner specified.

## D-002 · Layer split

- **Date:** 2026-07-27
- **Status:** accepted
- **Decision:** `engine/` (reusable) · `profile/` (personal) · `generated/` (outputs)
- **Rationale:** Product owner architecture preference; enables multi-person reuse.

## D-003 · Project memory via docs

- **Date:** 2026-07-27
- **Status:** accepted
- **Decision:** Maintain `CURRENT_STATE.md`, `NEXT_TASK.md`, `DECISIONS.md` as session-independent memory.
- **Rationale:** Product owner requirement for resumability across machines/tools.

## D-004 · License

- **Date:** 2026-07-27
- **Status:** provisional
- **Decision:** MIT
- **Needs confirmation:** Yes — MIT / Apache-2.0 / proprietary / other?

## D-005 · Primary OS

- **Date:** 2026-07-27
- **Status:** provisional
- **Decision:** macOS (darwin) as primary local runtime
- **Rationale:** Current development machine. Linux CI via GitHub Actions.
- **Needs confirmation:** Local-only focus, or also target Linux/Windows?

## D-006 · Python version

- **Date:** 2026-07-27
- **Status:** provisional
- **Decision:** Require Python ≥ 3.12; develop on 3.13.5 available locally
- **Needs confirmation:** Pin exactly to 3.12 for broader compatibility?

## D-007 · Node version

- **Date:** 2026-07-27
- **Status:** provisional
- **Decision:** Node 22.x (local has v22.17.1) for website/dashboard
- **Needs confirmation:** Yes / prefer 20 LTS?

## D-008 · JS package manager

- **Date:** 2026-07-27
- **Status:** provisional
- **Decision:** npm (available; pnpm/yarn not installed)
- **Needs confirmation:** npm / pnpm / yarn?

## D-009 · Database

- **Date:** 2026-07-27
- **Status:** provisional
- **Decision:** SQLite for jobs/applications/analytics; schema designed for later Postgres migration
- **Rationale:** Matches roadmap; zero ops for local-first use
- **Needs confirmation:** SQLite only, or start with Postgres/Supabase?

## D-010 · Runtime topology

- **Date:** 2026-07-27
- **Status:** provisional
- **Decision:** Local-first engine; cloud deploy for website (Vercel) and CI (GitHub Actions)
- **Needs confirmation:** Local only / local+cloud / cloud-primary?

## D-011 · GitHub Actions

- **Date:** 2026-07-27
- **Status:** provisional
- **Decision:** Yes — lint + pytest on PR/push
- **Needs confirmation:** Yes / no?

## D-012 · Vercel for portfolio

- **Date:** 2026-07-27
- **Status:** provisional
- **Decision:** Yes for Phase 3 website
- **Needs confirmation:** Yes / Netlify / GitHub Pages / other?

## D-013 · Docker

- **Date:** 2026-07-27
- **Status:** provisional
- **Decision:** Provide Dockerfile + compose for engine reproducibility; not required for daily local use
- **Needs confirmation:** Required / optional / skip?

## D-014 · AI providers

- **Date:** 2026-07-27
- **Status:** provisional
- **Decision:** Provider interface supporting OpenAI-compatible APIs + optional Ollama local
- **Needs confirmation:** Preferred primary: OpenAI / Anthropic / Gemini / Ollama-only / other?

## D-015 · Python packaging

- **Date:** 2026-07-27
- **Status:** provisional
- **Decision:** `pyproject.toml` with setuptools; CLI entry `career-os`
- **Needs confirmation:** Prefer uv/poetry later?

## D-016 · Application automation policy

- **Date:** 2026-07-27
- **Status:** accepted
- **Decision:** Playwright may fill forms and upload files but **must never click Submit**
- **Rationale:** Product owner safety requirement.

## D-017 · Truthfulness policy

- **Date:** 2026-07-27
- **Status:** accepted
- **Decision:** Never fabricate experience, metrics, publications, or skills
- **Rationale:** Product owner safety requirement.

## D-018 · Work authorization

- **Date:** 2026-07-27
- **Status:** accepted
- **Decision:** Indian passport; US F-1 graduate student; graduating May 2027; ~3 years post-grad OPT/STEM OPT available; long-term sponsorship still needed
- **Rationale:** Product owner provided.

## D-019 · Location preference

- **Date:** 2026-07-27
- **Status:** accepted
- **Decision:** Prefer United States and Remote roles
- **Rationale:** Product owner provided.

## D-020 · Salary policy

- **Date:** 2026-07-27
- **Status:** accepted
- **Decision:** No salary expectation for any role; do not filter or negotiate on salary floor in the engine by default
- **Rationale:** Product owner provided.

## D-021 · Deferred profile details

- **Date:** 2026-07-27
- **Status:** accepted
- **Decision:** Remaining Phase 1 fields stay as TODO placeholders until product owner supplies them (`profile/PROFILE_TODO.md`)
- **Rationale:** Product owner will answer later.

## D-022 · Resume rules defaults

- **Date:** 2026-07-27
- **Status:** provisional
- **Decision:** One-page ATS resume; metrics-preferred bullets; action verbs; high ATS optimization; Helvetica-like LaTeX font
- **Rationale:** Unblocked Phases 2/6 while product owner deferred style questionnaire.

## D-023 · Website aesthetic defaults

- **Date:** 2026-07-27
- **Status:** provisional
- **Decision:** Light editorial engineering aesthetic (moss/sand/ember); Fraunces + Source Sans 3; research+industry hybrid; no blog yet
- **Rationale:** Unblocked Phase 3; revise when product owner specifies branding.

## D-024 · Job sources policy

- **Date:** 2026-07-27
- **Status:** accepted
- **Decision:** Enable Greenhouse/Lever/Ashby/RemoteOK public APIs; keep LinkedIn/Indeed/Workday/Google Jobs disabled until explicit approval
- **Rationale:** ToS/credential safety.

## D-026 · Arjun target search context

- **Date:** 2026-07-27
- **Status:** accepted
- **Decision:** Store titles/companies/any-mode/industry in `profile/targets.yaml`, mirrored into preferences + internship mode + ranking company boost
- **Titles:** Mechanical Engineering Intern; Thermal Engineer Intern; Thermal Design Engineer Intern
- **Mode:** any (remote + hybrid + onsite)
- **Focus:** industry roles across EV, HVAC, energy/utilities, O&G, industrial, aerospace, tech thermal
- **Rationale:** Product-owner answers from Arjun (Notion Resources link is private; not scraped)

---

## Notes from resume seed (partially confirmed)

Source: `profile/assets/ArjunAPResume.pdf` + product-owner updates 2026-07-27.

- Name: Arjun Arumuga Perumal
- Location: College Station, Texas
- Email / phone: confirmed
- Nationality: Indian passport
- Visa: F-1; OPT/STEM OPT ~3 years post May 2027; sponsorship needed long-term
- MS ME @ Texas A&M: start 2025, graduate May 2027 (GPA 3.33/4)
- B.Tech ME @ VIT Chennai (GPA 8.36/10) — exact dates TODO
- Target: engineering internship Fall 2026 / Spring 2027
- Locations: United States, Remote
- Salary: none
- Open items: `profile/PROFILE_TODO.md`
