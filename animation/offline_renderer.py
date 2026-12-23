"""100% Offline Procedural 2D Animation, Title Card & Animatic Video Renderer (Zero AI required)."""

from pathlib import Path
import subprocess
from typing import Any
import wave
import numpy as np
from PIL import Image, ImageDraw


def _write_ambient_wav(wav_path: Path, duration_sec: float = 2.0, freq_hz: float = 220.0, sample_rate: int = 44100) -> None:
    t = np.linspace(0, duration_sec, int(sample_rate * duration_sec), endpoint=False)
    # Soft cinematic pad chord (root + fifth + octave with fade in/out)
    signal = 0.25 * np.sin(2 * np.pi * freq_hz * t) + 0.15 * np.sin(2 * np.pi * (freq_hz * 1.5) * t)
    fade = np.minimum(1.0, np.minimum(t / 0.2, (duration_sec - t) / 0.2))
    pcm = (signal * fade * 32767).astype(np.int16)
    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm.tobytes())


def render_offline_animation_mp4(
    title: str,
    subtitle: str,
    output_mp4: Path,
    duration_sec: float = 2.0,
    fps: int = 24,
    width: int = 1280,
    height: int = 720,
) -> dict[str, Any]:
    """Render an animated 2D motion-graphics MP4 + synthesized audio completely offline using Pillow, NumPy, and FFmpeg."""
    output_mp4.parent.mkdir(parents=True, exist_ok=True)
    frames_dir = output_mp4.parent / f"_{output_mp4.stem}_frames"
    frames_dir.mkdir(parents=True, exist_ok=True)
    wav_path = output_mp4.parent / f"_{output_mp4.stem}_audio.wav"

    total_frames = max(1, int(duration_sec * fps))
    for i in range(total_frames):
        progress = i / max(1, total_frames - 1)
        img = Image.new("RGB", (width, height), color=(12, 14, 20))
        draw = ImageDraw.Draw(img)

        # Animated cinematic wipe bar & letterbox
        bar_w = int((width - 200) * progress)
        draw.rectangle([(100, height // 2 + 40), (100 + bar_w, height // 2 + 46)], fill=(245, 158, 11))
        draw.rectangle([(0, 0), (width, 60)], fill=(0, 0, 0))
        draw.rectangle([(0, height - 60), (width, height)], fill=(0, 0, 0))

        # Animated title slide-in
        x_offset = int(100 + (1.0 - progress) * 40)
        draw.text((x_offset, height // 2 - 40), title.upper(), fill=(244, 244, 245))
        draw.text((100, height // 2), subtitle, fill=(161, 161, 170))
        img.save(frames_dir / f"frame_{i:04d}.png", format="PNG")

    _write_ambient_wav(wav_path, duration_sec=duration_sec)

    cmd = [
        "ffmpeg", "-y",
        "-framerate", str(fps),
        "-i", str(frames_dir / "frame_%04d.png"),
        "-i", str(wav_path),
        "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "128k",
        "-shortest",
        str(output_mp4),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)

    # Clean up temporary frames and wav
    for f in frames_dir.glob("*.png"):
        f.unlink(missing_ok=True)
    frames_dir.rmdir()
    wav_path.unlink(missing_ok=True)

    if proc.returncode != 0:
        raise RuntimeError(f"Offline animation render failed: {proc.stderr[-300:]}")

    return {
        "output_mp4": str(output_mp4),
        "duration_sec": duration_sec,
        "fps": fps,
        "resolution": f"{width}x{height}",
        "ai_used": False,
        "status": "rendered_offline",
    }
