"""Skill gap aggregation across ranked jobs."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from career_os.core.db import RankingRow, get_database
from career_os.core.text import write_text


def aggregate_skill_gaps(root: Path) -> dict:
    db = get_database(root)
    counter: Counter[str] = Counter()
    total_rankings = 0
    with db.session() as session:
        rows = session.query(RankingRow).all()
        total_rankings = len(rows)
        for row in rows:
            if not row.skill_gaps_json:
                continue
            try:
                gaps = json.loads(row.skill_gaps_json)
            except json.JSONDecodeError:
                continue
            counter.update(gaps)
    denom = total_rankings or 1
    ranked = [
        {
            "skill": skill,
            "count": count,
            "pct_of_rankings": round(100.0 * count / denom, 1),
        }
        for skill, count in counter.most_common()
    ]
    report = {
        "rankings_analyzed": total_rankings,
        "gaps": ranked,
        "recommendations": [
            f"Consider learning {g['skill']} — appeared in {g['pct_of_rankings']}% of ranked JDs"
            for g in ranked[:8]
        ],
    }
    out = root / "generated" / "reports" / "skill_gaps.json"
    write_text(out, json.dumps(report, indent=2))
    md_lines = ["# Skill Gap Tracker", "", f"Rankings analyzed: {total_rankings}", ""]
    for g in ranked[:20]:
        md_lines.append(f"- {g['skill']}: {g['pct_of_rankings']}% ({g['count']})")
    md_lines.append("")
    md_lines.append("## Recommendations")
    for r in report["recommendations"]:
        md_lines.append(f"- {r}")
    write_text(root / "generated" / "reports" / "skill_gaps.md", "\n".join(md_lines) + "\n")
    return report
