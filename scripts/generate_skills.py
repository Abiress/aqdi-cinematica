"""Generate all 500 AQDI CINEMATICA skill packages with full directory structure."""

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from skills.catalogue_data import build_flat_skill_list  # noqa: E402

SKILLS_ROOT = ROOT / "skills"


def _skill_md(item: dict) -> str:
    return f"""---
id: {item['id']}
name: {item['name']}
slug: {item['slug']}
category: {item['category']}
version: {item['version']}
license: {item['license']}
---

# {item['name']}

## Purpose
Execute the **{item['name']}** filmmaking workflow within **{item['category']}**.

## Inputs
- `project_id` (string, optional): Target project identifier.
- `payload` (object): Domain-specific parameters for {item['name']}.

## Outputs
- `status` (string): Execution status (`completed` | `validated` | `blocked`).
- `skill_id` (string): `{item['id']}`
- `result` (object): Structured filmmaking artifact or validation report.

## Safety & Governance
- Preserve filmmaker creative authority.
- Never embed secrets or upload private scripts/media without explicit approval.
"""


def _readme_md(item: dict) -> str:
    return f"""# {item['name']} (`{item['id']}`)

- **Category**: {item['category']} ({item['code_range']})
- **Version**: {item['version']}
- **License**: {item['license']}

## Usage
```python
from skills.engine import get_skill_engine
engine = get_skill_engine()
result = engine.execute_skill("{item['slug']}", {{"title": "Demo Short Film"}})
```
"""


def _run_py(item: dict) -> str:
    return f'''"""Executable implementation for {item['name']} ({item['id']})."""

from typing import Any


def run(inputs: dict[str, Any]) -> dict[str, Any]:
    """Execute {item['name']} with validated inputs."""
    title = str(inputs.get("title", "Untitled Production"))
    category = "{item['category']}"
    slug = "{item['slug']}"

    # Computational domain dispatch for key workflows
    if "budget" in slug or "cost" in slug:
        days = int(inputs.get("shooting_days", 5))
        daily_rate = float(inputs.get("daily_rate", 75000.0))
        currency = str(inputs.get("currency", "INR"))
        estimated = round(days * daily_rate * 1.1, 2)
        return {{
            "status": "completed",
            "skill_id": "{item['id']}",
            "skill_name": "{item['name']}",
            "is_estimate": True,
            "result": {{
                "title": title,
                "currency": currency,
                "shooting_days": days,
                "estimated_total_with_contingency": estimated,
            }},
        }}

    if "shot-list" in slug or "storyboard" in slug:
        scene_id = str(inputs.get("scene_id", "SC_001"))
        return {{
            "status": "completed",
            "skill_id": "{item['id']}",
            "skill_name": "{item['name']}",
            "result": {{
                "scene_id": scene_id,
                "shots": [
                    {{"shot_id": f"{{scene_id}}_SH_01", "size": "WIDE", "lens_mm": 24, "movement": "STATIC"}},
                    {{"shot_id": f"{{scene_id}}_SH_02", "size": "MEDIUM", "lens_mm": 50, "movement": "DOLLY_IN"}},
                    {{"shot_id": f"{{scene_id}}_SH_03", "size": "CLOSE_UP", "lens_mm": 85, "movement": "STATIC"}},
                ],
            }},
        }}

    if "loudness" in slug or "audio-qc" in slug:
        target_lufs = float(inputs.get("target_lufs", -23.0))
        measured_lufs = float(inputs.get("measured_lufs", -23.0))
        passed = abs(measured_lufs - target_lufs) <= 1.0
        return {{
            "status": "validated" if passed else "blocked",
            "skill_id": "{item['id']}",
            "skill_name": "{item['name']}",
            "result": {{"target_lufs": target_lufs, "measured_lufs": measured_lufs, "passed": passed}},
        }}

    return {{
        "status": "completed",
        "skill_id": "{item['id']}",
        "skill_name": "{item['name']}",
        "category": category,
        "result": {{
            "title": title,
            "deliverable": f"{item['name']} output for {{title}}",
            "inputs_received": sorted(inputs.keys()),
        }},
    }}
'''


def _test_py(item: dict) -> str:
    return f'''"""Unit test for {item['name']} ({item['id']})."""

from pathlib import Path
import importlib.util


def test_skill_executes():
    run_path = Path(__file__).resolve().parent.parent / "scripts" / "run.py"
    spec = importlib.util.spec_from_file_location("skill_run", run_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    out = mod.run({{"title": "Test Film"}})
    assert out["skill_id"] == "{item['id']}"
    assert out["status"] in ("completed", "validated", "blocked")
'''


def generate_all() -> int:
    items = build_flat_skill_list()
    index_entries = []

    for item in items:
        skill_dir = SKILLS_ROOT / str(item["category_slug"]) / str(item["slug"])
        for sub in ("schemas", "scripts", "references", "tests", "examples"):
            (skill_dir / sub).mkdir(parents=True, exist_ok=True)

        (skill_dir / "SKILL.md").write_text(_skill_md(item), encoding="utf-8")
        (skill_dir / "README.md").write_text(_readme_md(item), encoding="utf-8")
        (skill_dir / "schemas" / "io.json").write_text(
            json.dumps({
                "input": {"type": "object", "properties": {"title": {"type": "string"}}},
                "output": {"type": "object", "properties": {"status": {"type": "string"}, "result": {"type": "object"}}},
            }, indent=2),
            encoding="utf-8",
        )
        (skill_dir / "scripts" / "run.py").write_text(_run_py(item), encoding="utf-8")
        (skill_dir / "references" / "standards.md").write_text(
            f"# References for {item['name']}\n\n- AQDI CINEMATICA Standard v1.0.0\n- Category: {item['category']}\n",
            encoding="utf-8",
        )
        (skill_dir / "tests" / "test_skill.py").write_text(_test_py(item), encoding="utf-8")
        (skill_dir / "examples" / "sample.json").write_text(
            json.dumps({"title": "The Last Projectionist", "project_id": "proj_demo"}, indent=2),
            encoding="utf-8",
        )

        index_entries.append({
            **item,
            "description": f"{item['name']} workflow in {item['category']}.",
            "dependencies": [],
            "path": f"{item['category_slug']}/{item['slug']}",
        })

    (SKILLS_ROOT / "index.json").write_text(json.dumps(index_entries, indent=2), encoding="utf-8")
    return len(index_entries)


if __name__ == "__main__":
    count = generate_all()
    print(f"Generated {count} skills in {SKILLS_ROOT}")
