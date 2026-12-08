"""Agent skills: SKILL.md with YAML frontmatter (name, description) + a procedure body.

Only name/description go into the system prompt; the body is loaded on demand by load_skill.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml


@dataclass(frozen=True)
class Skill:
    name: str
    description: str
    body: str
    path: Path


def parse_skill(path: Path) -> Skill:
    raw = path.read_text(encoding="utf-8")
    if not raw.startswith("---"):
        raise ValueError(f"{path}: SKILL.md must start with YAML frontmatter")
    _, front, body = raw.split("---", 2)
    meta = yaml.safe_load(front) or {}
    if not meta.get("name") or not meta.get("description"):
        raise ValueError(f"{path}: frontmatter needs name and description")
    return Skill(name=meta["name"], description=" ".join(str(meta["description"]).split()),
                 body=body.strip(), path=path)


class SkillRegistry:
    def __init__(self, skills_dir: Path):
        self.skills: dict[str, Skill] = {}
        self.loaded: set[str] = set()  # skills whose full body was loaded in this session
        for skill_md in sorted(Path(skills_dir).glob("*/SKILL.md")):
            s = parse_skill(skill_md)
            self.skills[s.name] = s

    def names(self) -> list[str]:
        return list(self.skills)

    def get(self, name: str) -> Skill | None:
        return self.skills.get((name or "").strip())

    def metadata_block(self) -> str:
        return "\n".join(f"- {s.name}: {s.description}" for s in self.skills.values())
