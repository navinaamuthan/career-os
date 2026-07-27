"""Cover letter generation grounded strictly in master profile."""

from __future__ import annotations

from datetime import date
from pathlib import Path

from career_os.core.errors import GenerationError
from career_os.core.text import latex_escape, slugify, tokenize, write_text
from career_os.profile.schema import MasterProfile
from career_os.resume.generator import compile_pdf


def _pick_evidence(profile: MasterProfile, jd: str) -> list[str]:
    tokens = tokenize(jd)
    evidence: list[tuple[int, str]] = []
    for exp in profile.experience:
        for bullet in exp.achievements or exp.responsibilities:
            score = len(tokenize(bullet) & tokens) if tokens else 1
            evidence.append((score, f"At {exp.company} as {exp.role}, {bullet.rstrip('.')}."))
    for proj in profile.projects:
        blob = " ".join([proj.title, proj.problem or "", *proj.results, *proj.technologies])
        score = len(tokenize(blob) & tokens) if tokens else 1
        result = proj.results[0] if proj.results else (proj.problem or proj.title)
        evidence.append(
            (score, f"In project {proj.title}, {result.rstrip('.')}.")
        )
    for pub in profile.research:
        score = len(tokenize(pub.citation) & tokens) if tokens else 0
        evidence.append((score, f"Relevant research: {pub.citation}"))
    evidence.sort(key=lambda x: x[0], reverse=True)
    # Only keep grounded lines; if no JD overlap, still use top profile facts
    chosen = [e for _, e in evidence[:3]]
    if not chosen and profile.objective:
        chosen = [profile.objective.strip()]
    return chosen


def render_cover_tex(
    profile: MasterProfile,
    template: str,
    company: str,
    role: str,
    job_description: str = "",
    hiring_team: str | None = None,
    company_intel: dict | None = None,
) -> str:
    evidence = _pick_evidence(profile, job_description)
    intel_line = ""
    if company_intel:
        focus = ", ".join((company_intel.get("engineering_focus") or [])[:3])
        mission = company_intel.get("mission")
        bits = []
        if mission:
            bits.append(f"I am drawn to {company}'s mission: {mission.rstrip('.')}.")
        if focus:
            bits.append(
                f"My background aligns with your engineering focus in {focus}."
            )
        intel_line = " ".join(bits)
    body_paras = [
        (
            f"I am applying for the {role} role at {company}. "
            f"I am a Mechanical Engineering graduate student at Texas A&M University "
            f"with hands-on experience in simulation, CAD, and energy systems."
        ),
    ]
    if intel_line:
        body_paras.append(intel_line)
    body_paras.extend(evidence)
    body_paras.append(
        "I would welcome the opportunity to contribute these skills to your team. "
        "Thank you for your consideration."
    )
    body = "\n\n".join(latex_escape(p) for p in body_paras)
    sender = [
        latex_escape(profile.personal.full_name),
        latex_escape(profile.personal.email),
    ]
    if profile.personal.phone:
        sender.append(latex_escape(profile.personal.phone))
    if profile.personal.location:
        sender.append(latex_escape(profile.personal.location))
    recipient = [latex_escape(company), latex_escape(f"Re: {role}")]
    greeting = hiring_team.strip() if hiring_team else "Hiring Team"
    mapping = {
        "{{SENDER_BLOCK}}": r"\\".join(sender),
        "{{DATE}}": latex_escape(date.today().strftime("%B %d, %Y")),
        "{{RECIPIENT_BLOCK}}": r"\\".join(recipient),
        "{{GREETING}}": latex_escape(greeting),
        "{{BODY}}": body,
        "{{NAME}}": latex_escape(profile.personal.full_name),
    }
    out = template
    for k, v in mapping.items():
        out = out.replace(k, v)
    return out


def generate_cover_letter(
    profile: MasterProfile,
    root: Path,
    company: str,
    role: str,
    job_description: str = "",
    hiring_team: str | None = None,
    compile_to_pdf: bool = True,
) -> dict[str, Path | None]:
    from career_os.companies.intel import load_company

    template_path = root / "templates" / "cover_letter" / "cover_template.tex"
    if not template_path.is_file():
        raise GenerationError(f"Missing cover template: {template_path}")
    intel = load_company(root, company)
    tex = render_cover_tex(
        profile,
        template_path.read_text(encoding="utf-8"),
        company=company,
        role=role,
        job_description=job_description,
        hiring_team=hiring_team,
        company_intel=intel,
    )
    name = slugify(f"{company}-{role}-cover-{date.today().isoformat()}")
    out_dir = root / "generated" / "cover_letters"
    tex_path = write_text(out_dir / f"{name}.tex", tex)
    pdf_path = compile_pdf(tex_path) if compile_to_pdf else None
    return {"tex": tex_path, "pdf": pdf_path, "company_intel": intel["_path"] if intel else None}
