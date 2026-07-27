"""Unit tests for ProjectPaths."""

from pathlib import Path

from career_os.core.paths import ProjectPaths


def test_project_paths_resolve_standard_layout(tmp_path: Path) -> None:
    (tmp_path / "engine").mkdir()
    (tmp_path / "profile").mkdir()
    (tmp_path / "generated").mkdir()
    paths = ProjectPaths.from_cwd(tmp_path)
    assert paths.master_profile == tmp_path / "profile" / "master_profile.yaml"
    assert paths.engine == tmp_path / "engine"


def test_ensure_runtime_dirs(tmp_path: Path) -> None:
    paths = ProjectPaths.from_cwd(tmp_path)
    paths.ensure_runtime_dirs()
    assert (tmp_path / "generated" / "resumes").is_dir()
    assert (tmp_path / "logs").is_dir()
    assert (tmp_path / "database").is_dir()
