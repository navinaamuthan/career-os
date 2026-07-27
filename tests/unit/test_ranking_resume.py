"""Unit tests for ranking and resume rendering."""

from pathlib import Path

from career_os.core.text import load_yaml
from career_os.jobs.models import JobPosting, dedupe_postings
from career_os.profile.loader import load_master_profile
from career_os.ranking.engine import FitCategory, rank_job
from career_os.resume.generator import render_resume_tex


def _profile():
    root = Path(__file__).resolve().parents[2]
    return load_master_profile(root / "profile" / "master_profile.yaml")


def test_rank_mechanical_intern_is_strong_fit() -> None:
    profile = _profile()
    job = JobPosting(
        source="fixture",
        company="Acme Energy",
        title="Mechanical Engineering Intern",
        location="Remote, United States",
        remote_type="remote",
        description="ANSYS Fluent SolidWorks thermal energy systems MATLAB Python internship",
    )
    result = rank_job(profile, job, root=Path(__file__).resolve().parents[2])
    assert result.score >= 50
    assert result.category in {
        FitCategory.PERFECT_FIT,
        FitCategory.ASPIRATIONAL,
    }


def test_rank_senior_director_is_overreach() -> None:
    profile = _profile()
    job = JobPosting(
        source="fixture",
        company="BigCo",
        title="Senior Director of Mechanical Engineering",
        description="20 years leadership experience required",
    )
    result = rank_job(profile, job, root=Path(__file__).resolve().parents[2])
    assert result.category == FitCategory.OVERREACH


def test_dedupe_postings() -> None:
    a = JobPosting(source="x", company="A", title="Intern", url="http://a")
    b = JobPosting(source="x", company="A", title="Intern", url="http://a")
    assert len(dedupe_postings([a, b])) == 1


def test_render_resume_contains_name() -> None:
    root = Path(__file__).resolve().parents[2]
    profile = _profile()
    rules = load_yaml(root / "config" / "resume_rules.yaml")
    template = (root / "templates" / "resume" / "resume_template.tex").read_text(
        encoding="utf-8"
    )
    tex, _meta = render_resume_tex(
        profile, rules, template, job_description="ANSYS SolidWorks"
    )
    assert "Arjun" in tex
    assert "Simulation Labs" in tex
    assert "\\begin{document}" in tex


def test_ontology_matches_cfd_via_fluent() -> None:
    from career_os.skills.ontology import load_ontology, match_score_tokens

    root = Path(__file__).resolve().parents[2]
    ont = load_ontology(root / "config" / "skills_ontology.yaml")
    matched, _ = match_score_tokens({"fluent", "ansys"}, {"cfd", "thermal"}, ont)
    assert "cfd" in matched or "thermal" in matched
