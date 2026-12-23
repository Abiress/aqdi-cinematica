"""Tests for all 100 Agent Registrations, Runtime, and 500 Skill Engine."""

from agents.catalogue import AGENT_CATALOGUE, DEPARTMENT_SUMMARY
from agents.runtime import AgentRuntime, get_agent_registry
from agents.schemas import AgentTaskRequest
from skills.engine import SkillEngine


def test_100_agents_registered():
    reg = get_agent_registry()
    assert reg.count() == 100
    assert len(DEPARTMENT_SUMMARY) == 10
    for dept, count in DEPARTMENT_SUMMARY.items():
        assert count == 10, f"Department {dept} has {count} agents, expected 10"
    assert len({a.id for a in AGENT_CATALOGUE}) == 100


def test_agent_runtime_execution(tmp_path):
    db_url = f"sqlite:///{tmp_path / 'test.db'}"
    runtime = AgentRuntime()
    res = runtime.execute(
        AgentTaskRequest(
            agent_id="agent_011",
            task="Draft opening scene",
            inputs={"title": "Midnight Reel", "premise": "An editor finds a hidden frame."},
        ),
        database_url=db_url,
    )
    assert res.status == "completed"
    assert res.agent_name == "Head Screenwriter"
    assert "INT." in res.outputs["screenplay"]

    shot_res = runtime.execute(
        AgentTaskRequest(agent_id="agent_034", task="Plan night exterior", inputs={"scene_id": "SC_002"}),
        database_url=db_url,
    )
    assert len(shot_res.outputs["shots"]) == 3


def test_500_skills_registered_and_executable(tmp_path):
    db_url = f"sqlite:///{tmp_path / 'skills.db'}"
    engine = SkillEngine()
    all_skills = engine.list_skills(database_url=db_url)
    assert len(all_skills) == 500

    # Progressive discovery & install/activate/remove
    found = engine.search_skills("shot list", database_url=db_url)
    assert any(s.slug == "shot-list-generation" for s in found)

    installed = engine.install_skill("shot-list-generation", database_url=db_url)
    assert installed.installed and installed.active

    instructions = engine.load_instructions("shot-list-generation")
    assert "# Shot List Generation" in instructions

    out = engine.execute_skill("production-budget-estimation", {"shooting_days": 4, "daily_rate": 50000, "currency": "INR"})
    assert out["is_estimate"] is True
    assert out["result"]["currency"] == "INR"
    assert out["result"]["estimated_total_with_contingency"] == 220000.0

    qc_out = engine.execute_skill("loudness-normalization", {"target_lufs": -23.0, "measured_lufs": -23.2})
    assert qc_out["status"] == "validated"

    assert engine.remove_skill("shot-list-generation", database_url=db_url) is True
