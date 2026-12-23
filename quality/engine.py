"""Quality Control Engine — Automated FFprobe validation & delivery manifest generation."""

from pathlib import Path
from typing import Any

from core.provenance import compute_sha256
from media.engine import probe_media


def run_quality_audit(
    media_path: Path,
    min_width: int = 1280,
    min_height: int = 720,
    expected_fps: float | None = None,
) -> dict[str, Any]:
    """Run automated technical QC on a rendered video master using FFprobe."""
    if not media_path.exists():
        return {"passed": False, "reason": f"Media file not found: {media_path}", "certified": False}

    info = probe_media(media_path)
    if "error" in info:
        return {"passed": False, "reason": info["error"], "certified": False}

    streams = info.get("streams", [])
    v_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)

    checks: list[dict[str, Any]] = []
    if not v_stream:
        checks.append({"check": "video_stream_present", "passed": False})
    else:
        w = int(v_stream.get("width", 0))
        h = int(v_stream.get("height", 0))
        checks.append({"check": "resolution", "passed": w >= min_width and h >= min_height, "value": f"{w}x{h}"})
        checks.append({"check": "codec", "passed": bool(v_stream.get("codec_name")), "value": v_stream.get("codec_name")})
        if expected_fps and v_stream.get("r_frame_rate"):
            num, den = v_stream["r_frame_rate"].split("/")
            fps = float(num) / float(den) if float(den) else 0.0
            checks.append({"check": "frame_rate", "passed": abs(fps - expected_fps) < 0.5, "value": round(fps, 3)})

    checks.append({"check": "audio_stream_present", "passed": a_stream is not None, "channels": a_stream.get("channels") if a_stream else 0})

    all_passed = all(c["passed"] for c in checks)
    return {
        "file": str(media_path),
        "sha256": compute_sha256(media_path),
        "duration_sec": float(info.get("format", {}).get("duration", 0.0) or 0.0),
        "checks": checks,
        "passed": all_passed,
        "certified": all_passed,
    }
