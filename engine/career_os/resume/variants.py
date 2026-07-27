"""Resume variant selection and emphasis application."""

from __future__ import annotations

from pathlib import Path

from career_os.core.text import load_yaml, tokenize


def load_variants(root: Path) -> dict:
    path = root / "config" / "resume_variants.yaml"
    data = load_yaml(path) if path.is_file() else {}
    return data.get("variants") or {}


def select_variant(root: Path, job_description: str = "", role: str = "") -> tuple[str, dict]:
    variants = load_variants(root)
    if not variants:
        return "mechanical", {}
    blob = f"{role}\n{job_description}".lower()
    tokens = tokenize(blob)
    best_name = "mechanical"
    best_score = -1
    for name, cfg in variants.items():
        score = 0
        for kw in cfg.get("boost_keywords") or []:
            if kw.lower() in blob or kw.lower() in tokens:
                score += 2
        for tech in cfg.get("boost_technologies") or []:
            if tech.lower() in blob:
                score += 3
        if name.replace("_", " ") in blob:
            score += 4
        if score > best_score:
            best_score = score
            best_name = name
    return best_name, variants.get(best_name) or {}
