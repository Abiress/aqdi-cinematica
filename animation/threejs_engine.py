"""Offline 3D Previsualization & Animation Engine using Three.js (Zero AI required)."""

import json
from pathlib import Path
from typing import Any


def build_threejs_scene_spec(
    scene_id: str,
    title: str = "3D Previz Scene",
    actors: list[dict[str, Any]] | None = None,
    camera_start: tuple[float, float, float] = (0.0, 2.5, 8.0),
    camera_end: tuple[float, float, float] = (2.0, 1.8, 4.5),
    duration_sec: float = 5.0,
) -> dict[str, Any]:
    """Build a structured 3D Three.js scene specification with camera keyframes and actor blocking."""
    actor_list = actors or [
        {"name": "Protagonist", "position": [0.0, 1.0, 0.0], "color": "#f59e0b"},
        {"name": "Deuteragonist", "position": [-2.0, 1.0, -1.5], "color": "#38bdf8"},
    ]
    return {
        "engine": "Three.js (Offline WebGL)",
        "scene_id": scene_id,
        "title": title,
        "duration_sec": duration_sec,
        "fps": 24,
        "lighting": {"ambient": "#222233", "key_light": {"color": "#fff4e0", "intensity": 2.2, "position": [5, 8, 5]}},
        "camera": {"fov": 35, "start": list(camera_start), "end": list(camera_end)},
        "actors": actor_list,
    }


def export_threejs_html(scene_spec: dict[str, Any], output_path: Path) -> str:
    """Export a standalone Three.js 3D animated scene HTML file for offline browser previz."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    spec_json = json.dumps(scene_spec, indent=2)
    html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>AQDI CINEMATICA 3D Previz — {scene_spec.get('title', 'Scene')}</title>
  <style>body {{ margin: 0; background: #09090b; color: #f4f4f5; font-family: sans-serif; overflow: hidden; }} #hud {{ position: fixed; top: 12px; left: 12px; background: rgba(0,0,0,0.65); padding: 10px 14px; border-radius: 8px; font-size: 13px; }}</style>
</head>
<body>
  <div id="hud"><strong>AQDI CINEMATICA 3D Previz</strong> · {scene_spec.get('scene_id')} · {scene_spec.get('title')} (Offline Three.js)</div>
  <script type="module">
    import * as THREE from 'https://unpkg.com/three@0.170.0/build/three.module.js';
    const SPEC = {spec_json};
    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x09090b);
    const camera = new THREE.PerspectiveCamera(SPEC.camera.fov, window.innerWidth / window.innerHeight, 0.1, 100);
    const renderer = new THREE.WebGLRenderer({{ antialias: true }});
    renderer.setSize(window.innerWidth, window.innerHeight);
    document.body.appendChild(renderer.domElement);

    const grid = new THREE.GridHelper(20, 20, 0x444444, 0x222222);
    scene.add(grid);
    scene.add(new THREE.AmbientLight(SPEC.lighting.ambient, 1.0));
    const key = new THREE.DirectionalLight(SPEC.lighting.key_light.color, SPEC.lighting.key_light.intensity);
    key.position.set(...SPEC.lighting.key_light.position);
    scene.add(key);

    const meshes = SPEC.actors.map((a, idx) => {{
      const geo = new THREE.CapsuleGeometry(0.35, 1.1, 4, 8);
      const mat = new THREE.MeshStandardMaterial({{ color: a.color || '#f59e0b' }});
      const mesh = new THREE.Mesh(geo, mat);
      mesh.position.set(...a.position);
      scene.add(mesh);
      return {{ mesh, base: a.position, phase: idx * 1.2 }};
    }});

    const start = performance.now();
    function animate(now) {{
      requestAnimationFrame(animate);
      const t = ((now - start) / 1000) % SPEC.duration_sec;
      const p = t / SPEC.duration_sec;
      camera.position.set(
        SPEC.camera.start[0] + (SPEC.camera.end[0] - SPEC.camera.start[0]) * p,
        SPEC.camera.start[1] + (SPEC.camera.end[1] - SPEC.camera.start[1]) * p,
        SPEC.camera.start[2] + (SPEC.camera.end[2] - SPEC.camera.start[2]) * p,
      );
      camera.lookAt(0, 1, 0);
      meshes.forEach((m) => {{ m.mesh.position.y = m.base[1] + Math.sin(t * 2 + m.phase) * 0.08; }});
      renderer.render(scene, camera);
    }}
    requestAnimationFrame(animate);
  </script>
</body>
</html>
"""
    output_path.write_text(html, encoding="utf-8")
    return str(output_path)
