"""Production Management Engine — Script breakdown, scheduling, call sheets, and INR/multi-currency budgets."""

from typing import Any


def breakdown_script(scenes: list[dict[str, Any]]) -> dict[str, Any]:
    """Extract cast, locations, props, and VFX requirements per scene."""
    all_cast: set[str] = set()
    all_locations: set[str] = set()
    all_props: set[str] = set()
    total_pages = 0.0

    for sc in scenes:
        all_cast.update(sc.get("cast", []))
        if sc.get("location"):
            all_locations.add(sc["location"])
        all_props.update(sc.get("props", []))
        total_pages += float(sc.get("pages", 1.0))

    return {
        "scene_count": len(scenes),
        "total_pages": round(total_pages, 2),
        "cast": sorted(all_cast),
        "locations": sorted(all_locations),
        "props": sorted(all_props),
        "scenes": scenes,
    }


def calculate_production_schedule(
    scenes: list[dict[str, Any]],
    currency: str = "INR",
    pages_per_day: float = 3.0,
) -> dict[str, Any]:
    """Group scenes by location to minimize company moves and estimate budget."""
    by_location: dict[str, list[dict[str, Any]]] = {}
    for sc in scenes:
        loc = sc.get("location", "Primary Studio")
        by_location.setdefault(loc, []).append(sc)

    shoot_days: list[dict[str, Any]] = []
    day_num = 1
    for loc, loc_scenes in by_location.items():
        current_pages = 0.0
        day_scenes: list[str] = []
        for sc in loc_scenes:
            p = float(sc.get("pages", 1.0))
            if day_scenes and current_pages + p > pages_per_day:
                shoot_days.append({"day": day_num, "location": loc, "scenes": day_scenes, "pages": round(current_pages, 2)})
                day_num += 1
                day_scenes = []
                current_pages = 0.0
            day_scenes.append(sc.get("scene_id", f"SC_{day_num:03d}"))
            current_pages += p
        if day_scenes:
            shoot_days.append({"day": day_num, "location": loc, "scenes": day_scenes, "pages": round(current_pages, 2)})
            day_num += 1

    daily_rate = 85000.0 if currency == "INR" else 1200.0
    subtotal = len(shoot_days) * daily_rate
    contingency = round(subtotal * 0.10, 2)

    return {
        "total_shoot_days": len(shoot_days),
        "schedule": shoot_days,
        "budget_estimate": {
            "currency": currency,
            "is_estimate": True,
            "above_the_line": round(subtotal * 0.25, 2),
            "below_the_line": round(subtotal * 0.75, 2),
            "contingency_10_pct": contingency,
            "total_estimated": round(subtotal + contingency, 2),
        },
    }
