"""Director & Cinematography Engine — Scene-to-Screen shot lists, lenses, and lighting plans."""

from typing import Any


def generate_shot_list(
    scene_id: str,
    scene_heading: str,
    action_summary: str,
) -> list[dict[str, Any]]:
    """Generate a technically complete shot list with unique shot IDs linked to scene_id."""
    is_night = "NIGHT" in scene_heading.upper()
    kelvin = 3200 if is_night else 5600
    return [
        {
            "shot_id": f"{scene_id}_SH_001",
            "scene_id": scene_id,
            "shot_size": "WIDE_ESTABLISHING",
            "angle": "EYE_LEVEL",
            "lens_mm": 24,
            "t_stop": "T2.8",
            "movement": "SLOW_DOLLY_IN",
            "lighting": {"key_kelvin": kelvin, "style": "Low-Key Motivated" if is_night else "Naturalistic"},
            "description": f"Establish geography for {scene_heading}: {action_summary[:80]}",
            "duration_sec": 6.0,
        },
        {
            "shot_id": f"{scene_id}_SH_002",
            "scene_id": scene_id,
            "shot_size": "MEDIUM_SHOT",
            "angle": "OVER_THE_SHOULDER",
            "lens_mm": 50,
            "t_stop": "T2.0",
            "movement": "STATIC",
            "lighting": {"key_kelvin": kelvin, "ratio": "4:1"},
            "description": "Primary dramatic coverage preserving 180-degree screen direction.",
            "duration_sec": 5.0,
        },
        {
            "shot_id": f"{scene_id}_SH_003",
            "scene_id": scene_id,
            "shot_size": "CLOSE_UP",
            "angle": "EYE_LEVEL",
            "lens_mm": 85,
            "t_stop": "T1.8",
            "movement": "SUBTLE_HANDHELD",
            "lighting": {"key_kelvin": kelvin, "rim": "Soft Warm Edge"},
            "description": "Emotional beat / reaction close-up.",
            "duration_sec": 4.0,
        },
    ]
