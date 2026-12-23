"""Production Capture & Media Management Engine — FFmpeg/FFprobe ingestion, SHA-256, proxies, backup verify."""

import json
from pathlib import Path
import shutil
import subprocess
from typing import Any

from core.provenance import compute_sha256


def probe_media(file_path: Path) -> dict[str, Any]:
    """Extract technical metadata using ffprobe."""
    if not file_path.exists():
        raise FileNotFoundError(f"Media file not found: {file_path}")
    cmd = [
        "ffprobe",
        "-v", "quiet",
        "-print_format", "json",
        "-show_format",
        "-show_streams",
        str(file_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if res.returncode != 0:
        return {"error": res.stderr.strip(), "path": str(file_path)}
    return json.loads(res.stdout)


def ingest_media_file(
    source_path: Path,
    vault_dir: Path,
    scene_id: str = "SC_001",
    shot_id: str = "SH_001",
    take: int = 1,
    generate_proxy: bool = True,
) -> dict[str, Any]:
    """Ingest media safely: copy to vault (never overwrite original), compute SHA-256, probe, and create proxy."""
    if not source_path.exists():
        raise FileNotFoundError(f"Source media not found: {source_path}")

    originals_dir = vault_dir / "originals"
    proxies_dir = vault_dir / "proxies"
    originals_dir.mkdir(parents=True, exist_ok=True)
    proxies_dir.mkdir(parents=True, exist_ok=True)

    sha256 = compute_sha256(source_path)
    dest_name = f"{scene_id}_{shot_id}_T{take:02d}_{sha256[:8]}{source_path.suffix}"
    dest_path = originals_dir / dest_name

    duplicate = dest_path.exists()
    if not duplicate:
        shutil.copy2(source_path, dest_path)

    metadata = probe_media(dest_path)
    proxy_path = None
    if generate_proxy and source_path.suffix.lower() in {".mp4", ".mov", ".mkv", ".avi", ".webm"}:
        proxy_file = proxies_dir / f"{dest_path.stem}_proxy.mp4"
        if not proxy_file.exists():
            cmd = [
                "ffmpeg", "-y", "-i", str(dest_path),
                "-vf", "scale=640:-2",
                "-c:v", "libx264", "-preset", "ultrafast", "-crf", "28",
                "-c:a", "aac", "-b:a", "96k",
                str(proxy_file),
            ]
            proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
            if proc.returncode == 0 and proxy_file.exists():
                proxy_path = str(proxy_file)
        else:
            proxy_path = str(proxy_file)

    return {
        "original_source": str(source_path),
        "vault_original": str(dest_path),
        "proxy_path": proxy_path,
        "sha256": sha256,
        "duplicate_detected": duplicate,
        "scene_id": scene_id,
        "shot_id": shot_id,
        "take": take,
        "streams": len(metadata.get("streams", [])),
        "duration_sec": float(metadata.get("format", {}).get("duration", 0.0) or 0.0),
    }


def verify_media_integrity(file_path: Path, expected_sha256: str) -> dict[str, Any]:
    """Verify file integrity against an expected SHA-256 checksum."""
    if not file_path.exists():
        return {"verified": False, "reason": "File missing"}
    actual = compute_sha256(file_path)
    return {
        "file": str(file_path),
        "verified": actual == expected_sha256,
        "expected_sha256": expected_sha256,
        "actual_sha256": actual,
    }
