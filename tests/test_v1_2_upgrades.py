"""Tests for v1.2 upgrades: CrewOrchestrator and deep computational skills."""

from fastapi.testclient import TestClient
from agents.orchestrator import CrewOrchestrator
from interfaces.api.app import app
from skills.engine import SkillEngine


def test_crew_orchestrator_end_to_end(tmp_path):
    db_url = f"sqlite:///{tmp_path / 'crew.db'}"
    res = CrewOrchestrator().run_crew_pipeline(
        title="The Last Projectionist",
        premise="An aging projectionist restores a lost reel before the theatre closes.",
        genre="Drama",
        currency="INR",
        database_url=db_url,
    )
    assert res.stages_completed == 7
    assert res.requires_human_approval is True
    assert res.steps[0].agent_id == "agent_001"
    assert res.steps[-1].agent_id == "agent_099"


def test_computational_skills_optics_pacing_finance():
    engine = SkillEngine()
    dof = engine.execute_skill("depth-of-field-planning", {"focal_mm": 50, "f_stop": 2.0, "subject_distance_m": 3.0})
    assert dof["computational_engine"] == "optics_v1"
    assert dof["result"]["horizontal_fov_deg"] > 0

    pacing = engine.execute_skill("narrative-pacing", {"pages": 15, "words": 2700})
    assert pacing["result"]["estimated_runtime_min"] == 15.0

    tax = engine.execute_skill("film-tax-incentive-research", {"qualified_spend": 2000000, "rebate_pct": 30, "currency": "INR"})
    assert tax["result"]["estimated_rebate"] == 600000.0


def test_orchestrate_api():
    client = TestClient(app)
    r = client.post(
        "/api/v1/agents/orchestrate",
        json={"title": "Echoes", "premise": "A sound engineer hears the past.", "genre": "Thriller"},
    )
    assert r.status_code == 200
    assert r.json()["stages_completed"] == 7
