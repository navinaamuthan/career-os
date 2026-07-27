"""Canonical project path helpers."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ProjectPaths:
    root: Path

    @classmethod
    def from_cwd(cls, cwd: Path | None = None) -> ProjectPaths:
        return cls(root=(cwd or Path.cwd()).resolve())

    @property
    def engine(self) -> Path:
        return self.root / "engine"

    @property
    def profile(self) -> Path:
        return self.root / "profile"

    @property
    def generated(self) -> Path:
        return self.root / "generated"

    @property
    def database(self) -> Path:
        return self.root / "database"

    @property
    def config(self) -> Path:
        return self.root / "config"

    @property
    def logs(self) -> Path:
        return self.root / "logs"

    @property
    def prompts(self) -> Path:
        return self.root / "prompts"

    @property
    def templates(self) -> Path:
        return self.root / "templates"

    @property
    def master_profile(self) -> Path:
        return self.profile / "master_profile.yaml"

    @property
    def preferences(self) -> Path:
        return self.profile / "preferences.yaml"

    def ensure_runtime_dirs(self) -> None:
        for path in (
            self.generated / "resumes",
            self.generated / "cover_letters",
            self.generated / "reports",
            self.generated / "applications",
            self.logs,
            self.database,
        ):
            path.mkdir(parents=True, exist_ok=True)
