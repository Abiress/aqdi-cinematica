"""Skill Engine for AQDI CINEMATICA — progressive discovery, installation, dependencies, and execution."""

from functools import lru_cache
import importlib.util
import json
from pathlib import Path
from typing import Any
from pydantic import BaseModel, Field

from core.database import SkillInstallRecord, get_session
from core.security import validate_sandbox_path


class SkillSummary(BaseModel):
    """Lightweight skill metadata loaded during progressive discovery."""

    number: int
    id: str
    slug: str
    name: str
    category: str
    category_slug: str
    version: str = "1.0.0"
    license: str = "Apache-2.0"
    description: str = ""
    dependencies: list[str] = Field(default_factory=list)
    installed: bool = False
    active: bool = False
    path: str = ""


class SkillEngine:
    """Manages discovery, installation, activation, and sandboxed execution of all 500 skills."""

    def __init__(self, skills_root: Path | None = None) -> None:
        self.skills_root = (skills_root or Path(__file__).resolve().parent).resolve()
        self.index_path = self.skills_root / "index.json"
        self._index_cache: list[dict[str, Any]] | None = None

    def _load_index(self) -> list[dict[str, Any]]:
        if self._index_cache is None:
            if self.index_path.exists():
                self._index_cache = json.loads(self.index_path.read_text(encoding="utf-8"))
            else:
                from skills.catalogue_data import build_flat_skill_list
                self._index_cache = build_flat_skill_list()
        return self._index_cache

    def list_skills(
        self,
        category: str | None = None,
        installed_only: bool = False,
        database_url: str | None = None,
    ) -> list[SkillSummary]:
        """Progressive discovery: return lightweight summaries without loading full SKILL.md."""
        with get_session(database_url) as session:
            installed_map = {
                r.skill_id: r for r in session.query(SkillInstallRecord).all()
            }

        results: list[SkillSummary] = []
        for item in self._load_index():
            if category and category.lower() not in item["category"].lower() and category.lower() != item["category_slug"]:
                continue
            rec = installed_map.get(item["slug"]) or installed_map.get(item["id"])
            is_inst = rec is not None
            if installed_only and not is_inst:
                continue
            results.append(
                SkillSummary(
                    number=int(item["number"]),
                    id=str(item["id"]),
                    slug=str(item["slug"]),
                    name=str(item["name"]),
                    category=str(item["category"]),
                    category_slug=str(item["category_slug"]),
                    version=str(item.get("version", "1.0.0")),
                    license=str(item.get("license", "Apache-2.0")),
                    description=str(item.get("description", f"{item['name']} workflow in {item['category']}.")),
                    dependencies=list(item.get("dependencies", [])),
                    installed=is_inst,
                    active=bool(rec.active) if rec else False,
                    path=str(item.get("path", f"{item['category_slug']}/{item['slug']}")),
                )
            )
        return results

    def search_skills(self, query: str, database_url: str | None = None) -> list[SkillSummary]:
        q = query.strip().lower()
        return [
            s
            for s in self.list_skills(database_url=database_url)
            if q in s.name.lower() or q in s.slug or q in s.category.lower() or q in s.id
        ]

    def get_skill(self, identifier: str, database_url: str | None = None) -> SkillSummary | None:
        ident = identifier.strip().lower()
        for s in self.list_skills(database_url=database_url):
            if ident in (s.id.lower(), s.slug.lower(), s.name.lower()):
                return s
        return None

    def load_instructions(self, identifier: str) -> str:
        """Load full SKILL.md only when activated or explicitly inspected."""
        skill = self.get_skill(identifier)
        if not skill:
            raise ValueError(f"Skill '{identifier}' not found")
        skill_dir = validate_sandbox_path(self.skills_root / skill.path, self.skills_root)
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.exists():
            raise FileNotFoundError(f"SKILL.md missing for '{skill.slug}'")
        return skill_md.read_text(encoding="utf-8")

    def install_skill(self, identifier: str, database_url: str | None = None) -> SkillSummary:
        skill = self.get_skill(identifier, database_url=database_url)
        if not skill:
            raise ValueError(f"Skill '{identifier}' not found")
        with get_session(database_url) as session:
            existing = session.get(SkillInstallRecord, skill.slug)
            if existing:
                existing.version = skill.version
                existing.active = True
            else:
                session.add(SkillInstallRecord(skill_id=skill.slug, version=skill.version, active=True))
            session.commit()
        skill.installed = True
        skill.active = True
        return skill

    def remove_skill(self, identifier: str, database_url: str | None = None) -> bool:
        skill = self.get_skill(identifier, database_url=database_url)
        if not skill:
            raise ValueError(f"Skill '{identifier}' not found")
        with get_session(database_url) as session:
            existing = session.get(SkillInstallRecord, skill.slug)
            if existing:
                session.delete(existing)
                session.commit()
                return True
        return False

    def activate_skill(self, identifier: str, active: bool = True, database_url: str | None = None) -> SkillSummary:
        skill = self.get_skill(identifier, database_url=database_url)
        if not skill:
            raise ValueError(f"Skill '{identifier}' not found")
        with get_session(database_url) as session:
            rec = session.get(SkillInstallRecord, skill.slug)
            if not rec:
                rec = SkillInstallRecord(skill_id=skill.slug, version=skill.version, active=active)
                session.add(rec)
            else:
                rec.active = active
            session.commit()
        skill.installed = True
        skill.active = active
        return skill

    def execute_skill(self, identifier: str, inputs: dict[str, Any] | None = None) -> dict[str, Any]:
        """Execute a skill's computational engine or scripts/run.py with sandboxed path validation."""
        skill = self.get_skill(identifier)
        if not skill:
            raise ValueError(f"Skill '{identifier}' not found")

        payload = inputs or {}
        from skills.computational import compute_skill_domain_result
        computed = compute_skill_domain_result(skill.slug, payload)
        if computed is not None:
            computed["skill_id"] = skill.id
            computed["skill_name"] = skill.name
            return computed

        skill_dir = validate_sandbox_path(self.skills_root / skill.path, self.skills_root)
        run_py = skill_dir / "scripts" / "run.py"
        if not run_py.exists():
            raise FileNotFoundError(f"Executable script missing for '{skill.slug}'")

        spec = importlib.util.spec_from_file_location(f"cinematica_skill_{skill.slug}", run_py)
        if not spec or not spec.loader:
            raise RuntimeError(f"Unable to load skill module '{skill.slug}'")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module.run(payload)


@lru_cache(maxsize=1)
def get_skill_engine() -> SkillEngine:
    return SkillEngine()
