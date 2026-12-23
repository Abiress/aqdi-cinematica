"""End-to-end media processing, OpenTimelineIO export, FFmpeg rough cut, loudness, and QC tests."""

import subprocess
from audio.engine import normalize_audio_loudness
from editing.engine import export_otio_file, render_rough_cut_ffmpeg
from media.engine import ingest_media_file, verify_media_integrity
from quality.engine import run_quality_audit
from release.engine import build_release_package


def _make_synthetic_clip(path, color="blue"):
    cmd = [
        "ffmpeg", "-y",
        "-f", "lavfi", "-i", f"color=c={color}:s=1280x720:d=1:r=24",
        "-f", "lavfi", "-i", "sine=frequency=440:duration=1",
        "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-shortest",
        str(path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    assert res.returncode == 0, res.stderr


def test_real_media_ingest_edit_loudness_qc_release(tmp_path):
    clip1 = tmp_path / "raw_1.mp4"
    clip2 = tmp_path / "raw_2.mp4"
    _make_synthetic_clip(clip1, "blue")
    _make_synthetic_clip(clip2, "red")

    vault = tmp_path / "vault"
    ing1 = ingest_media_file(clip1, vault, scene_id="SC_001", shot_id="SH_001", take=1)
    assert ing1["streams"] == 2
    assert ing1["proxy_path"] is not None
    assert verify_media_integrity(clip1, ing1["sha256"])["verified"] is True

    # Duplicate detection
    ing1_dup = ingest_media_file(clip1, vault, scene_id="SC_001", shot_id="SH_001", take=1)
    assert ing1_dup["duplicate_detected"] is True

    # OpenTimelineIO export
    otio_path = export_otio_file(
        "Short Film Cut",
        [{"name": "SH_001", "path": str(clip1), "duration_sec": 1.0}, {"name": "SH_002", "path": str(clip2), "duration_sec": 1.0}],
        tmp_path / "edit.otio",
        fps=24.0,
    )
    assert "OTIO_SCHEMA" in open(otio_path, encoding="utf-8").read()

    # FFmpeg rough cut assembly
    rough_cut = tmp_path / "rough_cut.mp4"
    render_res = render_rough_cut_ffmpeg([clip1, clip2], rough_cut)
    assert render_res["status"] == "rendered"
    assert rough_cut.exists()

    # Loudness normalization
    master = tmp_path / "master_norm.mp4"
    norm_res = normalize_audio_loudness(rough_cut, master)
    assert norm_res["status"] == "normalized"

    # Automated FFprobe QC
    qc = run_quality_audit(master, min_width=1280, min_height=720, expected_fps=24.0)
    assert qc["passed"] is True
    assert qc["certified"] is True

    # Release gate
    rel = build_release_package("proj_demo", "Demo Short", qc_passed=qc["passed"], human_approved=True)
    assert rel["release_ready"] is True
