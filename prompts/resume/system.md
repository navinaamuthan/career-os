# Resume generation prompt contract (Phase 6)

## Inputs

- `master_profile` (YAML object)
- `job_description` (text)
- `resume_rules` (YAML object)
- `template_path` (LaTeX)

## Hard constraints

1. Never invent employers, degrees, metrics, skills, or publications.
2. Only rephrase or select from profile facts.
3. Prefer metrics when present in profile.
4. One page unless rules say otherwise.
5. ATS-safe: no tables for core content unless template requires.

## Output

- `resume.tex` content only
- `omissions` list: profile items intentionally left out
- `warnings` list: JD requirements not evidenced in profile
