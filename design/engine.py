"""Art & Production Design Engine — Sets, costumes, props, and creature specs."""

from typing import Any


def build_art_department_package(project_title: str, scenes: list[dict[str, Any]]) -> dict[str, Any]:
    locations = sorted({s.get("location", "Studio") for s in scenes})
    props = sorted({p for s in scenes for p in s.get("props", [])})
    return {
        "project": project_title,
        "sets": [{"location": loc, "status": "design_planned"} for loc in locations],
        "props_manifest": [{"prop": p, "hero_count": 1, "stunt_count": 1} for p in props],
        "costume_continuity_required": True,
    }
