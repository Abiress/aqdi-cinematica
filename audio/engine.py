"""Sound & Music Engine — Sound design plans, EBU R128 loudness normalization, and cue sheets."""

from pathlib import Path
import subprocess
from typing import Any


def build_sound_design_plan(scene_id: str, mood: str = "atmospheric") -> dict[str, Any]:
    return {
        "scene_id": scene_id,
        "mood": mood,
        "stems": ["DIALOGUE", "FOLEY", "AMBIENCE", "SFX", "SCORE"],
        "target_loudness_lufs": -23.0,
        "true_peak_dbtp": -1.0,
        "compliance_standard": "EBU R128",
    }


def normalize_audio_loudness(
    input_media: Path,
    output_media: Path,
    target_lufs: float = -23.0,
    true_peak: float = -1.0,
) -> dict[str, Any]:
    """Apply EBU R128 loudness normalization via FFmpeg loudnorm filter."""
    if not input_media.exists():
        raise FileNotFoundError(f"Input media not found: {input_media}")
    output_media.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-i", str(input_media),
        "-af", f"loudnorm=I={target_lufs}:TP={true_peak}:LRA=7",
        "-c:v", "copy",
        str(output_media),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg loudnorm failed: {proc.stderr[-300:]}")
    return {
        "input": str(input_media),
        "output": str(output_media),
        "target_lufs": target_lufs,
        "true_peak_dbtp": true_peak,
        "status": "normalized",
    }
