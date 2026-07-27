"""Unit tests for master profile loading."""

from pathlib import Path

import pytest
import yaml
from career_os.core.errors import ProfileError
from career_os.profile.loader import load_master_profile


def test_load_minimal_valid_profile(tmp_path: Path) -> None:
    path = tmp_path / "master_profile.yaml"
    path.write_text(
        yaml.dump(
            {
                "schema_version": "1.0.0",
                "personal": {
                    "full_name": "Test User",
                    "email": "test@example.com",
                },
            }
        ),
        encoding="utf-8",
    )
    profile = load_master_profile(path)
    assert profile.personal.full_name == "Test User"


def test_missing_profile_raises(tmp_path: Path) -> None:
    with pytest.raises(ProfileError):
        load_master_profile(tmp_path / "missing.yaml")


def test_seed_profile_in_repo_validates() -> None:
    root = Path(__file__).resolve().parents[2]
    seed = root / "profile" / "master_profile.yaml"
    if not seed.is_file():
        pytest.skip("seed profile not present")
    profile = load_master_profile(seed)
    assert "Arjun" in profile.personal.full_name
