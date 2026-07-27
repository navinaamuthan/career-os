"""Resume explainability — companion audit trail for each generated resume."""

from __future__ import annotations

import json
from pathlib import Path

from career_os.core.text import write_text


def write_explanation(
    out_dir: Path,
    stem: str,
    *,
    variant: str,
    variant_cfg: dict,
    company: str | None,
    role: str | None,
    changes: list[str],
    included_projects: list[str],
    removed_or_deprioritized: list[str],
    jd_keywords_used: list[str],
) -> Path:
    payload = {
        "variant": variant,
        "variant_description": variant_cfg.get("description"),
        "company": company,
        "role": role,
        "changes": changes,
        "included_projects": included_projects,
        "removed_or_deprioritized": removed_or_deprioritized,
        "jd_keywords_used": jd_keywords_used,
    }
    json_path = write_text(out_dir / f"{stem}.explanation.json", json.dumps(payload, indent=2))
    lines = [
        f"# Resume explanation — {stem}",
        "",
        f"**Variant:** {variant} — {variant_cfg.get('description', '')}",
        f"**Target:** {company or 'general'} / {role or 'resume'}",
        "",
        "## Changes",
    ]
    for c in changes:
        lines.append(f"- {c}")
    lines += ["", "## Projects emphasized"]
    for p in included_projects:
        lines.append(f"- {p}")
    lines += ["", "## Deprioritized"]
    for p in removed_or_deprioritized or ["(none)"]:
        lines.append(f"- {p}")
    lines += ["", "## JD keywords used for selection"]
    for k in jd_keywords_used or ["(none)"]:
        lines.append(f"- {k}")
    write_text(out_dir / f"{stem}.explanation.md", "\n".join(lines) + "\n")
    return json_path
