"""Export master profile to website JSON (Phase 10)."""

from __future__ import annotations

import json
from pathlib import Path

from career_os.core.text import write_text
from career_os.profile.loader import load_master_profile
from career_os.profile.schema import MasterProfile


def profile_to_website_json(profile: MasterProfile) -> dict:
    return {
        "personal": profile.personal.model_dump(mode="json"),
        "objective": profile.objective,
        "education": [e.model_dump(mode="json") for e in profile.education],
        "experience": [e.model_dump(mode="json") for e in profile.experience],
        "projects": [p.model_dump(mode="json") for p in profile.projects],
        "research": [r.model_dump(mode="json") for r in profile.research],
        "skills": profile.skills.model_dump(mode="json"),
        "leadership": [item.model_dump(mode="json") for item in profile.leadership],
        "certifications": [c.model_dump(mode="json") for c in profile.certifications],
        "preferences": profile.preferences.model_dump(mode="json"),
    }


def export_website_content(root: Path) -> Path:
    from career_os.core.text import slugify

    profile = load_master_profile(root / "profile" / "master_profile.yaml")
    data = profile_to_website_json(profile)
    # Per-project and publication pages as JSON fragments
    projects_dir = root / "website" / "content" / "projects"
    pubs_dir = root / "website" / "content" / "publications"
    projects_dir.mkdir(parents=True, exist_ok=True)
    pubs_dir.mkdir(parents=True, exist_ok=True)
    project_slugs = []
    for proj in profile.projects:
        slug = slugify(proj.title)
        project_slugs.append(slug)
        write_text(
            projects_dir / f"{slug}.json",
            json.dumps(proj.model_dump(mode="json"), indent=2),
        )
    for i, pub in enumerate(profile.research):
        slug = slugify(f"pub-{pub.year or i}-{pub.kind}")
        write_text(
            pubs_dir / f"{slug}.json",
            json.dumps(pub.model_dump(mode="json"), indent=2),
        )
    data["project_slugs"] = project_slugs
    out = root / "website" / "content" / "profile.json"
    write_text(out, json.dumps(data, indent=2))
    write_text(root / "website" / "public" / "profile.json", json.dumps(data, indent=2))

    # Simple RSS feed from research + projects
    items = []
    for proj in profile.projects:
        items.append(
            f"<item><title>{proj.title}</title>"
            f"<description>{proj.problem or ''}</description></item>"
        )
    for pub in profile.research:
        items.append(
            f"<item><title>Publication</title><description>{pub.citation}</description></item>"
        )
    rss = (
        '<?xml version="1.0"?><rss version="2.0"><channel>'
        f"<title>{profile.personal.full_name}</title>"
        + "".join(items)
        + "</channel></rss>"
    )
    write_text(root / "website" / "public" / "feed.xml", rss)
    return out
