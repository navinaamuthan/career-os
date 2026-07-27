"""Configuration search modes."""

from __future__ import annotations

from pathlib import Path

import yaml

from career_os.core.text import load_yaml, write_text


def modes_path(root: Path) -> Path:
    return root / "config" / "modes.yaml"


def load_modes(root: Path) -> dict:
    return load_yaml(modes_path(root))


def get_active_mode(root: Path) -> tuple[str, dict]:
    data = load_modes(root)
    name = data.get("active") or "internship"
    modes = data.get("modes") or {}
    return name, modes.get(name) or {}


def set_active_mode(root: Path, name: str) -> dict:
    data = load_modes(root)
    modes = data.get("modes") or {}
    if name not in modes:
        raise ValueError(f"Unknown mode '{name}'. Known: {sorted(modes)}")
    data["active"] = name
    write_text(modes_path(root), yaml.safe_dump(data, sort_keys=False))
    # Propagate into preferences.yaml search block
    prefs_path = root / "profile" / "preferences.yaml"
    prefs = load_yaml(prefs_path) if prefs_path.is_file() else {}
    mode = modes[name]
    search = prefs.get("search") or {}
    search["keywords"] = mode.get("keywords") or search.get("keywords") or []
    search["remote"] = mode.get("remote", search.get("remote"))
    search["hybrid"] = mode.get("hybrid", search.get("hybrid"))
    search["onsite"] = mode.get("onsite", search.get("onsite"))
    search["include_internships"] = mode.get("include_internships", True)
    search["include_graduate_roles"] = mode.get("include_graduate_roles", False)
    search["include_research_roles"] = mode.get("include_research_roles", True)
    prefs["search"] = search
    prefs["active_mode"] = name
    write_text(prefs_path, yaml.safe_dump(prefs, sort_keys=False))
    return mode
