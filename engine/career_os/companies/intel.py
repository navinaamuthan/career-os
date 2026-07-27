"""Company intelligence loader (public facts only)."""

from __future__ import annotations

from pathlib import Path

from career_os.core.text import load_yaml, slugify


def company_path(root: Path, company: str) -> Path | None:
    companies = root / "companies"
    if not companies.is_dir():
        return None
    slug = slugify(company)
    direct = companies / f"{slug}.yaml"
    if direct.is_file():
        return direct
    # fuzzy: filename contained in company or vice versa
    for path in companies.glob("*.yaml"):
        stem = path.stem.lower()
        if stem in company.lower() or company.lower() in stem:
            return path
    return None


def load_company(root: Path, company: str) -> dict | None:
    path = company_path(root, company)
    if not path:
        return None
    data = load_yaml(path)
    data["_path"] = str(path)
    data["_slug"] = path.stem
    return data


def list_companies(root: Path) -> list[str]:
    companies = root / "companies"
    if not companies.is_dir():
        return []
    return sorted(p.stem for p in companies.glob("*.yaml"))
