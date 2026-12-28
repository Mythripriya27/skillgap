from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
import networkx as nx


@dataclass(frozen=True)
class GapReport:
    role: str
    matched: list[str]
    missing: list[str]
    learning_order: list[str]
    unknown: list[str]


def _normalize_token(text: str) -> str:
    return " ".join(text.strip().lower().split())


def load_catalog(path: str | Path) -> dict:
    with Path(path).open("r", encoding="utf-8") as f:
        return json.load(f)


def build_alias_lookup(skills: dict) -> dict[str, str]:
    lookup: dict[str, str] = {}
    for skill_id, info in skills.items():
        lookup[_normalize_token(skill_id)] = skill_id
        lookup[_normalize_token(info["name"])] = skill_id
        for alias in info.get("aliases", []):
            lookup[_normalize_token(alias)] = skill_id
    return lookup


def normalize_skills(raw_skills: list[str], skills: dict) -> tuple[set[str], list[str]]:
    lookup = build_alias_lookup(skills)
    matched_ids: set[str] = set()
    unknown: list[str] = []

    for item in raw_skills:
        key = _normalize_token(item)
        if key in lookup:
            matched_ids.add(lookup[key])
        else:
            unknown.append(item)
    return matched_ids, unknown


def prerequisite_order(target_skills: set[str], skills: dict) -> list[str]:
    """Return target_skills ordered so prerequisites appear before dependents."""
    graph = nx.DiGraph()
    needed: set[str] = set(target_skills)

    stack = list(target_skills)
    while stack:
        current = stack.pop()
        graph.add_node(current)
        for prereq in skills.get(current, {}).get("prereqs", []):
            graph.add_edge(prereq, current)
            if prereq not in needed:
                needed.add(prereq)
                stack.append(prereq)

    if not nx.is_directed_acyclic_graph(graph):
        raise ValueError("Skill prerequisite graph contains a cycle.")

    ordered = list(nx.topological_sort(graph))
    return [node for node in ordered if node in target_skills]


def analyze_gap(user_skills: list[str], role: str, catalog: dict) -> GapReport:
    skills = catalog["skills"]
    roles = catalog["roles"]
    if role not in roles:
        raise KeyError(f"Unknown role: {role}")

    have_ids, unknown = normalize_skills(user_skills, skills)
    required_ids = set(roles[role])

    matched = sorted(required_ids & have_ids)
    missing_set = required_ids - have_ids
    learning_order = prerequisite_order(missing_set, skills)

    return GapReport(
        role=role,
        matched=matched,
        missing=sorted(missing_set),
        learning_order=learning_order,
        unknown=unknown,
    )