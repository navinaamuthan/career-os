"""Load and validate master_profile.yaml."""

from __future__ import annotations

from pathlib import Path

import yaml

from career_os.core.errors import ProfileError
from career_os.profile.schema import MasterProfile


def load_master_profile(path: Path) -> MasterProfile:
    if not path.is_file():
        raise ProfileError(f"Master profile not found: {path}")
    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise ProfileError(f"Invalid YAML in {path}: {exc}") from exc
    if not isinstance(raw, dict):
        raise ProfileError(f"Master profile must be a mapping: {path}")
    try:
        return MasterProfile.model_validate(raw)
    except Exception as exc:  # pydantic ValidationError
        raise ProfileError(f"Profile validation failed for {path}: {exc}") from exc
