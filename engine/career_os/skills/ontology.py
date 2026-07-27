"""Skills ontology loader and expansion for matching."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from career_os.core.text import load_yaml, tokenize


@dataclass
class OntologyIndex:
    """Maps every token to related concept tokens (self + ancestors + descendants)."""

    related: dict[str, set[str]] = field(default_factory=dict)
    labels: dict[str, str] = field(default_factory=dict)  # token -> canonical label

    def expand(self, tokens: set[str]) -> set[str]:
        out: set[str] = set(tokens)
        for t in tokens:
            out |= self.related.get(t, set())
        return out

    def related_concepts(self, token: str) -> set[str]:
        return self.related.get(token, {token})


def _walk(
    node: dict,
    path: list[str],
    edges: list[tuple[str, str]],
    labels: dict[str, str],
) -> None:
    for name, body in node.items():
        body = body or {}
        aliases = list(body.get("aliases") or [])
        children = body.get("children") or {}
        labels[name.lower()] = name
        for alias in aliases:
            labels[alias.lower()] = name
        full_path = path + [name]
        for a in full_path:
            for b in full_path:
                edges.append((a, b))
            # connect aliases of this node to path
            for alias in aliases:
                for b in full_path:
                    edges.append((alias, b))
                    edges.append((b, alias))
        if children:
            _walk(children, full_path, edges, labels)


def load_ontology(path: Path) -> OntologyIndex:
    raw = load_yaml(path) if path.is_file() else {}
    nodes = raw.get("nodes") or {}
    edges: list[tuple[str, str]] = []
    labels: dict[str, str] = {}
    _walk(nodes, [], edges, labels)

    related: dict[str, set[str]] = {}
    for a, b in edges:
        for ta in tokenize(a):
            for tb in tokenize(b):
                related.setdefault(ta, set()).add(tb)
            related.setdefault(ta, set()).add(ta)
    # also index multi-word labels as joined tokens already via tokenize
    for label in labels:
        for t in tokenize(label):
            related.setdefault(t, set()).add(t)
            for other in tokenize(labels[label]):
                related.setdefault(t, set()).add(other)
    return OntologyIndex(related=related, labels=labels)


def expand_profile_skills(skill_tokens: set[str], ontology: OntologyIndex) -> set[str]:
    return ontology.expand(skill_tokens)


def match_score_tokens(
    profile_tokens: set[str],
    jd_tokens: set[str],
    ontology: OntologyIndex,
) -> tuple[set[str], set[str]]:
    """Return (matched_jd_tokens, expanded_profile_tokens)."""
    expanded = ontology.expand(profile_tokens)
    matched = set()
    for jt in jd_tokens:
        if jt in expanded or ontology.expand({jt}) & expanded:
            matched.add(jt)
    return matched, expanded
