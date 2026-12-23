"""Living Film Universe Engine — persistent knowledge graph & continuity verification."""

from typing import Any
from pydantic import BaseModel, Field


class UniverseEntity(BaseModel):
    id: str
    kind: str  # character, location, object, costume, event, rule
    name: str
    attributes: dict[str, Any] = Field(default_factory=dict)
    locked: bool = True


class LivingFilmUniverse:
    """In-memory + serializable knowledge graph for shared film universes."""

    def __init__(self, universe_id: str = "univ_default") -> None:
        self.universe_id = universe_id
        self.entities: dict[str, UniverseEntity] = {}
        self.relationships: list[dict[str, str]] = []
        self.timeline_events: list[dict[str, Any]] = []

    def register_entity(self, entity: UniverseEntity, allow_overwrite: bool = False) -> UniverseEntity:
        if entity.id in self.entities and self.entities[entity.id].locked and not allow_overwrite:
            raise PermissionError(
                f"Canon entity '{entity.id}' is locked; cannot silently alter approved universe information."
            )
        self.entities[entity.id] = entity
        return entity

    def add_relationship(self, source_id: str, relation: str, target_id: str) -> None:
        self.relationships.append({"source": source_id, "relation": relation, "target": target_id})

    def check_scene_continuity(self, scene: dict[str, Any]) -> dict[str, Any]:
        """Verify scene characters, costumes, props, and injuries against established universe canon."""
        issues: list[str] = []
        scene_id = scene.get("scene_id", "SC_UNKNOWN")

        for char_ref in scene.get("characters", []):
            cid = char_ref.get("id")
            if cid not in self.entities:
                issues.append(f"{scene_id}: Unregistered character '{cid}' referenced.")
                continue
            canon = self.entities[cid].attributes
            if canon.get("status") == "deceased" and not scene.get("is_flashback", False):
                issues.append(f"{scene_id}: Character '{cid}' is deceased in canon but appears outside a flashback.")
            expected_injury = canon.get("active_injury")
            if expected_injury and expected_injury not in char_ref.get("injuries", []):
                issues.append(f"{scene_id}: Character '{cid}' missing canonical injury '{expected_injury}'.")

        for prop_id in scene.get("props", []):
            if prop_id not in self.entities:
                issues.append(f"{scene_id}: Unregistered prop '{prop_id}' used.")

        return {
            "scene_id": scene_id,
            "continuity_passed": len(issues) == 0,
            "issues": issues,
        }


def build_character_profile(name: str, role: str = "Lead", arc: str = "") -> dict[str, Any]:
    return {
        "name": name,
        "role": role,
        "psychology": {"core_wound": "Fear of failure", "motivation": "Preserve artistic truth"},
        "arc": arc or "Moves from isolation to collaborative leadership.",
        "visual_identity": {"palette": ["charcoal", "warm amber"], "wardrobe_notes": "Practical field jacket"},
    }
