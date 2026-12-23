"""Animation Engine — 2D, 3D, and Motion Capture pipeline specifications."""

from typing import Any


def create_animation_shot_plan(shot_id: str, style: str = "3d", fps: int = 24) -> dict[str, Any]:
    return {
        "shot_id": shot_id,
        "style": style,
        "fps": fps,
        "stages": ["layout", "blocking", "spline", "lighting_render", "comp"],
        "mocap_consent_required": style in {"mocap", "3d_mocap"},
    }
