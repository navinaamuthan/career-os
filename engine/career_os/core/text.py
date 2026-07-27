"""Shared text / latex helpers."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path


def slugify(value: str, max_len: int = 60) -> str:
    value = value.lower().strip()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    value = value.strip("-")
    return value[:max_len] or "item"


def content_hash(*parts: str) -> str:
    joined = "|".join(p.strip().lower() for p in parts)
    return hashlib.sha256(joined.encode("utf-8")).hexdigest()[:32]


def latex_escape(text: str) -> str:
    replacements = {
        "\\": r"\textbackslash{}",
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
        "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
    }
    return "".join(replacements.get(ch, ch) for ch in text)


def load_yaml(path: Path) -> dict:
    import yaml

    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    return raw if isinstance(raw, dict) else {}


def write_text(path: Path, content: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path


ACTION_VERBS = {
    "led",
    "designed",
    "developed",
    "optimized",
    "conducted",
    "created",
    "implemented",
    "improved",
    "analyzed",
    "built",
    "managed",
    "collaborated",
    "achieved",
    "utilized",
    "applied",
    "enhanced",
    "provided",
    "leveraged",
}


def tokenize(text: str) -> set[str]:
    return {t for t in re.findall(r"[a-zA-Z][a-zA-Z0-9+#.-]*", text.lower()) if len(t) > 2}
