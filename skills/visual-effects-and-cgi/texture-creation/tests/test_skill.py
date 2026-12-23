"""Unit test for Texture Creation (skill_333)."""

from pathlib import Path
import importlib.util


def test_skill_executes():
    run_path = Path(__file__).resolve().parent.parent / "scripts" / "run.py"
    spec = importlib.util.spec_from_file_location("skill_run", run_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    out = mod.run({"title": "Test Film"})
    assert out["skill_id"] == "skill_333"
    assert out["status"] in ("completed", "validated", "blocked")
