"""VFX Engine — Blender, Natron, ComfyUI, OpenEXR, and provenance tracking."""

import shutil
from typing import Any


def detect_vfx_tools() -> dict[str, bool]:
    """Detect installed external VFX/3D tools on the system."""
    return {
        "blender": shutil.which("blender") is not None,
        "natron": shutil.which("Natron") is not None or shutil.which("natron") is not None,
        "ffmpeg": shutil.which("ffmpeg") is not None,
    }


def create_vfx_shot_spec(shot_id: str, tasks: list[str], color_space: str = "ACEScg") -> dict[str, Any]:
    return {
        "shot_id": shot_id,
        "tasks": tasks,
        "working_color_space": color_space,
        "deliverable_format": "OpenEXR (16-bit half-float)",
        "tools_available": detect_vfx_tools(),
        "status": "planned",
    }
