"""Application analytics and reporting."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from career_os.core.db import ApplicationRow, RankingRow, get_database
from career_os.core.text import write_text


def compute_analytics(root: Path) -> dict:
    db = get_database(root)
    with db.session() as session:
        apps = session.query(ApplicationRow).all()
        rankings = session.query(RankingRow).all()

    status_counts = Counter(a.status for a in apps)
    total = len(apps) or 1
    interviews = status_counts.get("interview", 0) + status_counts.get("offer", 0)
    offers = status_counts.get("offer", 0)
    waiting = status_counts.get("waiting", 0)
    rejected = status_counts.get("rejected", 0)
    responded = interviews + offers + rejected

    category_counts = Counter(r.category for r in rankings)
    gap_counter: Counter[str] = Counter()
    for r in rankings:
        if r.skill_gaps_json:
            try:
                gaps = json.loads(r.skill_gaps_json)
                gap_counter.update(gaps)
            except json.JSONDecodeError:
                pass

    report = {
        "applications_total": len(apps),
        "by_status": dict(status_counts),
        "interview_rate": round(interviews / total, 3),
        "offer_rate": round(offers / total, 3),
        "response_rate": round(responded / total, 3) if apps else 0.0,
        "waiting": waiting,
        "rankings_total": len(rankings),
        "by_fit_category": dict(category_counts),
        "top_skill_gaps": gap_counter.most_common(15),
        "companies": sorted({a.company for a in apps}),
    }
    return report


def write_weekly_report(root: Path) -> Path:
    report = compute_analytics(root)
    lines = [
        "# Career OS Weekly Report",
        "",
        f"- Applications: {report['applications_total']}",
        f"- Interview rate: {report['interview_rate']:.1%}",
        f"- Offer rate: {report['offer_rate']:.1%}",
        f"- Response rate: {report['response_rate']:.1%}",
        "",
        "## Status breakdown",
    ]
    for status, count in sorted(report["by_status"].items()):
        lines.append(f"- {status}: {count}")
    lines.append("")
    lines.append("## Fit categories")
    for cat, count in sorted(report["by_fit_category"].items()):
        lines.append(f"- {cat}: {count}")
    lines.append("")
    lines.append("## Top skill gaps")
    for skill, count in report["top_skill_gaps"]:
        lines.append(f"- {skill}: {count}")
    out = root / "generated" / "reports" / "weekly_report.md"
    return write_text(out, "\n".join(lines) + "\n")
