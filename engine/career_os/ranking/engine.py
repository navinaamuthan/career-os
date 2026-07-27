"""Deterministic job ranking against master profile (ontology-aware)."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path

from career_os.core.modes import get_active_mode
from career_os.core.text import tokenize
from career_os.jobs.models import JobPosting
from career_os.profile.schema import MasterProfile
from career_os.skills.ontology import load_ontology, match_score_tokens


class FitCategory(StrEnum):
    PERFECT_FIT = "perfect_fit"
    ASPIRATIONAL = "aspirational"
    UNDERFIT = "underfit"
    OVERREACH = "overreach"


@dataclass
class RankResult:
    category: FitCategory
    score: float
    reasons: list[str] = field(default_factory=list)
    skill_gaps: list[str] = field(default_factory=list)
    resume_strategy: str = ""


def _profile_skill_tokens(profile: MasterProfile) -> set[str]:
    s = profile.skills
    bags = (
        s.programming
        + s.engineering_software
        + s.cad
        + s.simulation
        + s.manufacturing
        + s.cloud
        + s.ai
        + s.other
    )
    for exp in profile.experience:
        bags.extend(exp.technologies)
    for proj in profile.projects:
        bags.extend(proj.technologies)
    tokens: set[str] = set()
    for item in bags:
        tokens |= tokenize(item)
    return tokens


def _profile_domain_tokens(profile: MasterProfile) -> set[str]:
    parts: list[str] = []
    if profile.objective:
        parts.append(profile.objective)
    parts.extend(profile.personal.preferred_industries)
    parts.extend(profile.preferences.preferred_job_titles)
    for exp in profile.experience:
        parts.extend(exp.achievements)
    for proj in profile.projects:
        parts.append(proj.title)
        parts.extend(proj.results)
    for pub in profile.research:
        parts.append(pub.citation)
    tokens: set[str] = set()
    for p in parts:
        tokens |= tokenize(p)
    return tokens


TOOLISH = {
    "python",
    "matlab",
    "simulink",
    "ansys",
    "fluent",
    "solidworks",
    "abaqus",
    "cfd",
    "fea",
    "cad",
    "thermal",
    "java",
    "sql",
    "aws",
    "catia",
    "comsol",
    "labview",
    "gdt",
    "gd&t",
}


def rank_job(
    profile: MasterProfile,
    job: JobPosting,
    root: Path | None = None,
) -> RankResult:
    root = root or Path.cwd()
    ontology = load_ontology(root / "config" / "skills_ontology.yaml")
    _, mode = get_active_mode(root)
    thresholds = mode.get("ranking") or {}
    perfect_t = float(thresholds.get("perfect_fit_threshold", 70))
    aspirational_t = float(thresholds.get("aspirational_threshold", 50))

    # Preferred companies from preferences / targets
    from career_os.core.text import load_yaml

    prefs = load_yaml(root / "profile" / "preferences.yaml")
    preferred_companies = [
        c.lower() for c in (prefs.get("search") or {}).get("preferred_companies") or []
    ]
    preferred_companies += [c.lower() for c in profile.preferences.dream_companies]

    jd = f"{job.title}\n{job.description or ''}"
    jd_tokens = tokenize(jd)
    skills = _profile_skill_tokens(profile)
    domains = _profile_domain_tokens(profile)

    skill_overlap, expanded_skills = match_score_tokens(skills, jd_tokens, ontology)
    domain_overlap = domains & jd_tokens

    title_tokens = tokenize(job.title)
    title_pref = {
        t.lower()
        for title in (
            list(profile.preferences.preferred_job_titles)
            + list(mode.get("preferred_job_titles") or [])
        )
        for t in tokenize(title)
    }
    title_hit = bool(title_tokens & title_pref) or any(
        t in job.title.lower()
        for t in ("intern", "co-op", "mechanical", "thermal", "cae")
    )

    location_score = 0.0
    loc = (job.location or "").lower()
    remote = (job.remote_type or "").lower()
    prefs_loc = [p.lower() for p in profile.personal.preferred_locations]
    if any("remote" in p for p in prefs_loc) and ("remote" in loc or remote == "remote"):
        location_score = 1.0
    elif any("united states" in p or p == "us" or p == "usa" for p in prefs_loc):
        if any(
            x in loc for x in ("united states", "usa", "us", "tx", "texas", "remote")
        ) or not loc:
            location_score = 0.8
        else:
            location_score = 0.3

    visa_note = ""
    if profile.preferences.visa_sponsorship_needed:
        blocked = ("citizenship required", "no sponsorship", "must be us citizen")
        if any(w in jd.lower() for w in blocked):
            visa_note = "JD may restrict sponsorship/citizenship"
            location_score *= 0.5
        else:
            visa_note = (
                "Sponsorship likely needed long-term; "
                "OPT/STEM OPT available ~3 years post-grad"
            )

    company_boost = 0.0
    company_hit = any(
        pref in job.company.lower() or job.company.lower() in pref
        for pref in preferred_companies
        if pref
    )
    if company_hit:
        company_boost = 0.15

    skill_ratio = len(skill_overlap) / max(1, min(12, len(jd_tokens)))
    domain_ratio = len(domain_overlap) / max(1, min(20, len(jd_tokens)))
    score = (
        0.30 * min(1.0, skill_ratio * 8)
        + 0.25 * min(1.0, domain_ratio * 6)
        + 0.20 * (1.0 if title_hit else 0.2)
        + 0.10 * location_score
        + company_boost
    )
    score = round(min(1.0, score) * 100, 1)

    toolish = {t for t in jd_tokens if t in TOOLISH}
    gaps = sorted(t for t in toolish if t not in expanded_skills)

    reasons: list[str] = []
    if company_hit:
        reasons.append(f"Target company match: {job.company}")
    if skill_overlap:
        reasons.append(
            f"Ontology-aware skill match: {', '.join(sorted(skill_overlap)[:8])}"
        )
    if domain_overlap:
        reasons.append(f"Domain overlap: {', '.join(sorted(domain_overlap)[:8])}")
    if title_hit:
        reasons.append("Title aligns with active mode / preferred titles")
    if location_score >= 0.8:
        reasons.append("Location/remote preference match")
    if visa_note:
        reasons.append(visa_note)

    senior = any(
        w in job.title.lower()
        for w in ("senior", "principal", "staff", "lead", "manager", "director")
    )
    intern = any(w in job.title.lower() for w in ("intern", "co-op", "coop", "graduate"))

    if senior:
        category = FitCategory.OVERREACH
        strategy = "Role looks senior — only apply if JD accepts new grads; otherwise skip."
    elif score >= perfect_t:
        category = FitCategory.PERFECT_FIT
        strategy = (
            "Lead with thermal/solar/ANSYS evidence; emphasize heat transfer + CAD."
            if company_hit
            else "Lead with Simulation Labs + solar tracking metrics; emphasize ANSYS/SolidWorks."
        )
    elif score >= aspirational_t or (intern and score >= aspirational_t - 10):
        category = FitCategory.ASPIRATIONAL
        strategy = "Emphasize transferable thermal/energy projects; address skill gaps honestly."
    else:
        category = FitCategory.UNDERFIT
        strategy = "Weak match — consider only if preferred company."

    return RankResult(
        category=category,
        score=score,
        reasons=reasons or ["Limited keyword overlap with profile"],
        skill_gaps=gaps,
        resume_strategy=strategy,
    )
