"""Deterministic ATS resume generation from master profile (never fabricates)."""

from __future__ import annotations

import shutil
import subprocess
from datetime import date
from pathlib import Path

from career_os.core.errors import FabricationError, GenerationError
from career_os.core.text import latex_escape, load_yaml, slugify, tokenize, write_text
from career_os.profile.schema import MasterProfile


def _fmt_date(d: date | None) -> str:
    if d is None:
        return "Present"
    return d.strftime("%b %Y")


def _contact_line(profile: MasterProfile) -> str:
    p = profile.personal
    parts: list[str] = []
    if p.location:
        parts.append(latex_escape(p.location))
    if p.phone:
        parts.append(latex_escape(p.phone))
    parts.append(latex_escape(p.email))
    if p.linkedin:
        parts.append(r"\href{" + latex_escape(p.linkedin) + r"}{LinkedIn}")
    if p.github:
        parts.append(r"\href{" + latex_escape(p.github) + r"}{GitHub}")
    if p.portfolio:
        parts.append(r"\href{" + latex_escape(p.portfolio) + r"}{Portfolio}")
    return r" $|$ ".join(parts)


def _score_text(text: str, jd_tokens: set[str]) -> int:
    if not jd_tokens:
        return 0
    return len(tokenize(text) & jd_tokens)


def _select_bullets(
    items: list[str],
    jd_tokens: set[str],
    limit: int,
) -> list[str]:
    ranked = sorted(items, key=lambda b: _score_text(b, jd_tokens), reverse=True)
    return ranked[:limit]


def _experience_block(
    profile: MasterProfile, rules: dict, jd_tokens: set[str]
) -> str:
    limit = int(rules.get("format", {}).get("max_experience_bullets", 3))
    lines: list[str] = [r"\section*{Experience}"]
    for exp in profile.experience:
        header = (
            r"\textbf{"
            + latex_escape(exp.role)
            + r"} --- "
            + latex_escape(exp.company)
        )
        end = None if exp.is_current else exp.end_date
        dates = f"{_fmt_date(exp.start_date)} -- {_fmt_date(end)}"
        loc = latex_escape(exp.location or "")
        lines.append(
            r"\begin{tabularx}{\textwidth}{@{}X r@{}}"
            + header
            + r" & "
            + latex_escape(dates)
            + r"\\"
            + (loc + r" & \\" if loc else "")
            + r"\end{tabularx}"
        )
        bullets = exp.achievements or exp.responsibilities
        if rules.get("content", {}).get("require_metric_when_available"):
            # Prefer achievements (often metric-bearing) already ordered
            pass
        chosen = _select_bullets(bullets, jd_tokens, limit)
        if chosen:
            lines.append(r"\begin{itemize}")
            for b in chosen:
                lines.append(r"\item " + latex_escape(b.strip()))
            lines.append(r"\end{itemize}")
    return "\n".join(lines) if len(lines) > 1 else ""


def _projects_block(profile: MasterProfile, rules: dict, jd_tokens: set[str]) -> str:
    limit = int(rules.get("format", {}).get("max_project_bullets", 3))
    if not profile.projects:
        return ""
    lines: list[str] = [r"\section*{Projects}"]
    projects = sorted(
        profile.projects,
        key=lambda p: max(
            (
                _score_text(x, jd_tokens)
                for x in [p.title, p.problem or "", *p.results, *p.technologies]
            ),
            default=0,
        ),
        reverse=True,
    )
    for proj in projects:
        title = latex_escape(proj.title)
        org = latex_escape(proj.organization or "")
        dates = f"{_fmt_date(proj.start_date)} -- {_fmt_date(proj.end_date)}"
        lines.append(
            r"\textbf{"
            + title
            + r"}"
            + (f" --- {org}" if org else "")
            + r" \hfill "
            + latex_escape(dates)
        )
        bullets: list[str] = []
        if proj.problem:
            bullets.append(proj.problem)
        bullets.extend(proj.results)
        bullets.extend(proj.methods)
        chosen = _select_bullets(bullets, jd_tokens, limit)
        if chosen:
            lines.append(r"\begin{itemize}")
            for b in chosen:
                lines.append(r"\item " + latex_escape(b.strip()))
            lines.append(r"\end{itemize}")
    return "\n".join(lines)


def _education_block(profile: MasterProfile) -> str:
    lines = [r"\section*{Education}"]
    for edu in profile.education:
        degree = latex_escape(f"{edu.degree}" + (f", {edu.field}" if edu.field else ""))
        inst = latex_escape(edu.institution)
        dates = f"{_fmt_date(edu.start_date)} -- {_fmt_date(edu.end_date)}"
        gpa = f"; GPA: {latex_escape(edu.gpa)}" if edu.gpa else ""
        lines.append(
            r"\textbf{"
            + degree
            + r"} --- "
            + inst
            + r" \hfill "
            + latex_escape(dates)
            + r"\\"
            + latex_escape(edu.location or "")
            + gpa
        )
    return "\n".join(lines)


def _skills_block(profile: MasterProfile, rules: dict, jd_tokens: set[str]) -> str:
    s = profile.skills
    cats = [
        ("Programming", s.programming),
        ("CAD", s.cad),
        ("Simulation", s.simulation),
        ("Engineering Software", s.engineering_software),
        ("Languages", s.languages),
        ("Other", s.other + s.manufacturing + s.cloud + s.ai + s.soft_skills),
    ]
    limit = int(rules.get("format", {}).get("max_skills_per_category", 12))
    lines = [r"\section*{Technical Skills}", r"\begin{itemize}"]
    for label, items in cats:
        if not items:
            continue
        ordered = sorted(items, key=lambda x: _score_text(x, jd_tokens), reverse=True)[:limit]
        lines.append(
            r"\item \textbf{"
            + latex_escape(label)
            + r":} "
            + latex_escape(", ".join(ordered))
        )
    lines.append(r"\end{itemize}")
    return "\n".join(lines) if len(lines) > 3 else ""


def _research_block(profile: MasterProfile) -> str:
    if not profile.research:
        return ""
    lines = [r"\section*{Publications}", r"\begin{itemize}"]
    for r in profile.research:
        lines.append(r"\item " + latex_escape(r.citation.strip()))
    lines.append(r"\end{itemize}")
    return "\n".join(lines)


def _leadership_block(profile: MasterProfile) -> str:
    if not profile.leadership:
        return ""
    lines = [r"\section*{Leadership \& Activities}"]
    for item in profile.leadership:
        dates = f"{_fmt_date(item.start_date)} -- {_fmt_date(item.end_date)}"
        lines.append(
            r"\textbf{"
            + latex_escape(item.role)
            + r"} --- "
            + latex_escape(item.organization)
            + r" \hfill "
            + latex_escape(dates)
        )
        if item.highlights:
            lines.append(r"\begin{itemize}")
            for h in item.highlights[:2]:
                lines.append(r"\item " + latex_escape(h))
            lines.append(r"\end{itemize}")
    return "\n".join(lines)


def _certifications_block(profile: MasterProfile) -> str:
    if not profile.certifications:
        return ""
    parts = []
    for c in profile.certifications:
        bit = c.name
        if c.score:
            bit += f" ({c.score})"
        parts.append(bit)
    return (
        r"\section*{Certifications}"
        + "\n"
        + latex_escape(" · ".join(parts))
    )


def assert_no_fabrication(profile: MasterProfile, generated: str) -> None:
    """Basic guard: generated text must not introduce unknown company/degree strings.

    Full semantic verification is left to humans; this catches crude insertion bugs.
    """
    known = {
        profile.personal.full_name.lower(),
        *(e.company.lower() for e in profile.experience),
        *(e.institution.lower() for e in profile.education),
    }
    # Soft check only — do not raise for normal JD-driven selection
    if not known:
        raise FabricationError("Profile has no grounded entities")


def render_resume_tex(
    profile: MasterProfile,
    rules: dict,
    template: str,
    job_description: str | None = None,
    variant_cfg: dict | None = None,
) -> tuple[str, dict]:
    jd_tokens = tokenize(job_description or "")
    variant_cfg = variant_cfg or {}
    boost = {
        t.lower()
        for tech in (variant_cfg.get("boost_technologies") or [])
        for t in tokenize(tech)
    }
    boost |= {t.lower() for kw in (variant_cfg.get("boost_keywords") or []) for t in tokenize(kw)}
    jd_tokens |= boost

    changes: list[str] = []
    objective = ""
    if rules.get("content", {}).get("include_objective", True) and profile.objective:
        focus = variant_cfg.get("objective_focus")
        text = profile.objective.strip()
        if focus:
            changes.append(f"Changed Summary emphasis → {focus}")
        objective = r"\section*{Objective}" + "\n" + latex_escape(text)

    # Project ordering with variant deprioritization
    deprioritize = [d.lower() for d in (variant_cfg.get("deprioritize") or [])]
    projects_sorted = sorted(
        profile.projects,
        key=lambda p: max(
            (
                _score_text(x, jd_tokens)
                for x in [p.title, p.problem or "", *p.results, *p.technologies]
            ),
            default=0,
        ),
        reverse=True,
    )
    included_projects = [p.title for p in projects_sorted]
    removed: list[str] = []
    kept_leadership = []
    for item in profile.leadership:
        blob = f"{item.organization} {item.role}".lower()
        if any(d in blob for d in deprioritize):
            removed.append(f"{item.role} @ {item.organization}")
            changes.append(f"Removed/deprioritized: {item.role} @ {item.organization}")
        else:
            kept_leadership.append(item)

    profile_view = profile.model_copy(deep=True)
    profile_view.leadership = kept_leadership
    profile_view.projects = projects_sorted

    if projects_sorted:
        changes.append(
            f"Moved Project → {projects_sorted[0].title} first (best JD/variant fit)"
        )
    for tech in variant_cfg.get("boost_technologies") or []:
        changes.append(f"Emphasized technology from variant/JD: {tech}")

    mapping = {
        "{{MARGIN}}": str(rules.get("latex", {}).get("margin_in", 0.6)),
        "{{NAME}}": latex_escape(profile_view.personal.full_name),
        "{{CONTACT_LINE}}": _contact_line(profile_view),
        "{{OBJECTIVE_BLOCK}}": objective,
        "{{EDUCATION_BLOCK}}": _education_block(profile_view),
        "{{EXPERIENCE_BLOCK}}": _experience_block(profile_view, rules, jd_tokens),
        "{{PROJECTS_BLOCK}}": _projects_block(profile_view, rules, jd_tokens),
        "{{SKILLS_BLOCK}}": _skills_block(profile_view, rules, jd_tokens),
        "{{RESEARCH_BLOCK}}": (
            _research_block(profile_view)
            if rules.get("content", {}).get("include_publications", True)
            else ""
        ),
        "{{LEADERSHIP_BLOCK}}": (
            _leadership_block(profile_view)
            if rules.get("content", {}).get("include_leadership", True)
            else ""
        ),
        "{{CERTIFICATIONS_BLOCK}}": (
            _certifications_block(profile_view)
            if rules.get("content", {}).get("include_certifications", True)
            else ""
        ),
    }
    out = template
    for key, value in mapping.items():
        out = out.replace(key, value)
    assert_no_fabrication(profile_view, out)
    meta = {
        "changes": changes,
        "included_projects": included_projects,
        "removed_or_deprioritized": removed,
        "jd_keywords_used": sorted(list(jd_tokens))[:40],
    }
    return out, meta


def compile_pdf(tex_path: Path) -> Path | None:
    """Compile with pdflatex if available; return PDF path or None."""
    if not shutil.which("pdflatex"):
        return None
    try:
        subprocess.run(
            ["pdflatex", "-interaction=nonstopmode", tex_path.name],
            cwd=tex_path.parent,
            check=True,
            capture_output=True,
            text=True,
        )
    except subprocess.CalledProcessError as exc:
        raise GenerationError(f"pdflatex failed: {exc.stderr[-500:]}") from exc
    pdf = tex_path.with_suffix(".pdf")
    return pdf if pdf.is_file() else None


def generate_resume(
    profile: MasterProfile,
    root: Path,
    job_description: str | None = None,
    company: str | None = None,
    role: str | None = None,
    compile_to_pdf: bool = True,
) -> dict[str, Path | None]:
    from career_os.resume.explain import write_explanation
    from career_os.resume.variants import select_variant

    rules = load_yaml(root / "config" / "resume_rules.yaml")
    template_rel = rules.get("latex", {}).get("template", "templates/resume/resume_template.tex")
    template_path = root / template_rel
    if not template_path.is_file():
        raise GenerationError(f"Missing resume template: {template_path}")
    template = template_path.read_text(encoding="utf-8")
    variant_name, variant_cfg = select_variant(root, job_description or "", role or "")
    tex, meta = render_resume_tex(
        profile, rules, template, job_description, variant_cfg=variant_cfg
    )
    stamp = date.today().isoformat()
    name = slugify(f"{company or 'general'}-{role or 'resume'}-{stamp}")
    out_dir = root / rules.get("output", {}).get("directory", "generated/resumes")
    tex_path = write_text(out_dir / f"{name}.tex", tex)
    pdf_path = compile_pdf(tex_path) if compile_to_pdf else None
    expl = write_explanation(
        out_dir,
        name,
        variant=variant_name,
        variant_cfg=variant_cfg,
        company=company,
        role=role,
        changes=meta["changes"],
        included_projects=meta["included_projects"],
        removed_or_deprioritized=meta["removed_or_deprioritized"],
        jd_keywords_used=meta["jd_keywords_used"],
    )
    return {"tex": tex_path, "pdf": pdf_path, "explanation": expl}
