"""Storyboard & Previsualization Engine — Panel generation, timing, and reference rendering."""

from pathlib import Path
from typing import Any
from PIL import Image, ImageDraw


def generate_storyboard_panels(
    scene_id: str,
    shots: list[dict[str, Any]],
    output_dir: Path | None = None,
) -> list[dict[str, Any]]:
    """Generate storyboard panels and optional PNG reference frames."""
    panels: list[dict[str, Any]] = []
    if output_dir:
        output_dir.mkdir(parents=True, exist_ok=True)

    for idx, shot in enumerate(shots, start=1):
        shot_id = shot.get("shot_id", f"{scene_id}_SH_{idx:03d}")
        panel_path = None
        if output_dir:
            img_path = output_dir / f"{shot_id}_previz.png"
            img = Image.new("RGB", (640, 360), color=(24, 28, 36))
            draw = ImageDraw.Draw(img)
            # 16:9 rule-of-thirds grid
            draw.line([(213, 0), (213, 360)], fill=(55, 65, 81), width=1)
            draw.line([(426, 0), (426, 360)], fill=(55, 65, 81), width=1)
            draw.line([(0, 120), (640, 120)], fill=(55, 65, 81), width=1)
            draw.line([(0, 240), (640, 240)], fill=(55, 65, 81), width=1)
            draw.rectangle([(16, 16), (624, 344)], outline=(245, 158, 11), width=2)
            draw.text((28, 28), f"AQDI CINEMATICA PREVIZ | {shot_id}", fill=(245, 158, 11))
            draw.text((28, 56), f"Size: {shot.get('shot_size', 'MEDIUM')} | Lens: {shot.get('lens_mm', 50)}mm", fill=(229, 231, 235))
            draw.text((28, 84), f"Move: {shot.get('movement', 'STATIC')}", fill=(156, 163, 175))
            img.save(img_path, format="PNG")
            panel_path = str(img_path)

        panels.append({
            "panel_number": idx,
            "shot_id": shot_id,
            "scene_id": scene_id,
            "duration_sec": float(shot.get("duration_sec", 4.0)),
            "lens_mm": shot.get("lens_mm", 50),
            "camera_movement": shot.get("movement", "STATIC"),
            "description": shot.get("description", ""),
            "reference_image_path": panel_path,
            "asset_status": "generated_previz_reference",
        })
    return panels
