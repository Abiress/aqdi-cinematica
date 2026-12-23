"""Editing Engine — OpenTimelineIO timeline construction, interchange, and FFmpeg assembly."""

from pathlib import Path
import subprocess
from typing import Any
import opentimelineio as otio


def build_otio_timeline(
    title: str,
    clips: list[dict[str, Any]],
    fps: float = 24.0,
) -> otio.schema.Timeline:
    """Build a real OpenTimelineIO Timeline from clip descriptors."""
    timeline = otio.schema.Timeline(name=title)
    video_track = otio.schema.Track(name="V1", kind=otio.schema.TrackKind.Video)

    for idx, c in enumerate(clips, start=1):
        dur = float(c.get("duration_sec", 4.0))
        src_range = otio.opentime.TimeRange(
            start_time=otio.opentime.RationalTime(0, fps),
            duration=otio.opentime.RationalTime(dur * fps, fps),
        )
        media_ref = otio.schema.ExternalReference(
            target_url=str(c.get("path", f"clip_{idx:03d}.mp4")),
            available_range=src_range,
        )
        clip = otio.schema.Clip(
            name=str(c.get("name", f"Clip_{idx:03d}")),
            media_reference=media_ref,
            source_range=src_range,
        )
        video_track.append(clip)

    timeline.tracks.append(video_track)
    return timeline


def build_otio_timeline_summary(
    title: str,
    clips: list[dict[str, Any]],
    fps: float = 24.0,
) -> dict[str, Any]:
    tl = build_otio_timeline(title, clips, fps)
    return {
        "timeline_name": tl.name,
        "fps": fps,
        "track_count": len(tl.tracks),
        "clip_count": len(tl.tracks[0]) if tl.tracks else 0,
        "otio_version": otio.__version__,
    }


def export_otio_file(
    title: str,
    clips: list[dict[str, Any]],
    output_path: Path,
    fps: float = 24.0,
) -> str:
    """Write an OpenTimelineIO (.otio) file to disk for Kdenlive / DaVinci Resolve interchange."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    tl = build_otio_timeline(title, clips, fps)
    otio.adapters.write_to_file(tl, str(output_path))
    return str(output_path)


def render_rough_cut_ffmpeg(clip_paths: list[Path], output_path: Path) -> dict[str, Any]:
    """Assemble video clips into a rough cut MP4 using FFmpeg concat demuxer."""
    if not clip_paths:
        raise ValueError("At least one clip path is required to render a rough cut")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    concat_file = output_path.parent / f"{output_path.stem}_concat.txt"
    lines = [f"file '{p.resolve()}'" for p in clip_paths]
    concat_file.write_text("\n".join(lines) + "\n", encoding="utf-8")

    cmd = [
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", str(concat_file),
        "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "128k",
        str(output_path),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    concat_file.unlink(missing_ok=True)
    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg rough cut failed: {proc.stderr[-300:]}")
    return {"output_path": str(output_path), "clip_count": len(clip_paths), "status": "rendered"}
