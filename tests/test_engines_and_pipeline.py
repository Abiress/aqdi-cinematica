"""Tests for Core, Providers, Story, Universe, Directing, Storyboard, Production, Casting, Legal, and Finance."""

import pytest
from casting.engine import ActorConsentRecord, verify_likeness_permission
from core.models import ApprovalAction, ApprovalStatus, PipelineStage, ProjectCreate
from core.project_service import advance_stage, create_project, get_project
from core.security import decide_human_approval, request_human_approval
from directing.engine import generate_shot_list
from finance.engine import build_financial_summary
from legal.engine import audit_rights_clearances
from production.engine import breakdown_script, calculate_production_schedule
from providers.registry import ModelClass, get_provider_registry
from story.engine import export_fdx_xml, generate_fountain_screenplay, validate_fountain_screenplay
from storyboard.engine import generate_storyboard_panels
from universe.engine import LivingFilmUniverse, UniverseEntity


def test_project_lifecycle_and_approval_gate(tmp_path):
    db_url = f"sqlite:///{tmp_path / 'proj.db'}"
    proj = create_project(ProjectCreate(title="Solaris Echo", genre="Sci-Fi"), database_url=db_url)
    assert proj.current_stage == PipelineStage.IDEATION

    updated = advance_stage(proj.id, PipelineStage.SCREENWRITING, database_url=db_url)
    assert updated.current_stage == PipelineStage.SCREENWRITING
    assert get_project(proj.id, database_url=db_url).title == "Solaris Echo"

    gate_id = request_human_approval(
        proj.id, ApprovalAction.PUBLISHING, "Approve festival screener upload", "agent_094", database_url=db_url
    )
    status = decide_human_approval(gate_id, True, "Abir Maheshwari", "Cleared", database_url=db_url)
    assert status == ApprovalStatus.APPROVED


def test_provider_routing_offline_fallback():
    reg = get_provider_registry()
    assert len(reg.list_providers()) >= 9
    route = reg.route_task(ModelClass.LANGUAGE, prefer_local=True)
    assert route["available"] is True


def test_screenplay_fountain_and_fdx():
    script = generate_fountain_screenplay("Test Film", author="Abir", premise="A clockmaker stops time.")
    val = validate_fountain_screenplay(script)
    assert val["valid"] is True
    assert val["scene_count"] >= 2
    fdx = export_fdx_xml(script)
    assert "<FinalDraft" in fdx
    assert "Scene Heading" in fdx


def test_living_universe_continuity_and_canon_lock():
    univ = LivingFilmUniverse("univ_1")
    univ.register_entity(
        UniverseEntity(id="char_arjun", kind="character", name="Arjun", attributes={"active_injury": "scar_left_hand"})
    )
    with pytest.raises(PermissionError):
        univ.register_entity(UniverseEntity(id="char_arjun", kind="character", name="Arjun", attributes={}))

    fail_check = univ.check_scene_continuity({"scene_id": "SC_005", "characters": [{"id": "char_arjun", "injuries": []}]})
    assert fail_check["continuity_passed"] is False

    pass_check = univ.check_scene_continuity(
        {"scene_id": "SC_005", "characters": [{"id": "char_arjun", "injuries": ["scar_left_hand"]}]}
    )
    assert pass_check["continuity_passed"] is True


def test_storyboard_production_casting_legal_finance(tmp_path):
    shots = generate_shot_list("SC_001", "INT. LAB - NIGHT", "Testing the lens.")
    panels = generate_storyboard_panels("SC_001", shots, output_dir=tmp_path / "sb")
    assert len(panels) == 3
    assert (tmp_path / "sb" / "SC_001_SH_001_previz.png").exists()

    scenes = [
        {"scene_id": "SC_001", "location": "Studio A", "pages": 2.0, "cast": ["Arjun"], "props": ["Reel"]},
        {"scene_id": "SC_002", "location": "Studio A", "pages": 2.0, "cast": ["Meera"], "props": ["Lamp"]},
    ]
    bd = breakdown_script(scenes)
    assert bd["total_pages"] == 4.0
    sched = calculate_production_schedule(scenes, currency="INR", pages_per_day=3.0)
    assert sched["total_shoot_days"] == 2
    assert sched["budget_estimate"]["currency"] == "INR"

    consent = ActorConsentRecord(actor_id="act_1", actor_name="Riya", role_name="Meera", voice_cloning_permitted=False)
    assert verify_likeness_permission(consent, "voice_cloning")["permitted"] is False

    rights = audit_rights_clearances([{"item": "Score Cue 1", "cleared": False}])
    assert rights["unresolved_count"] == 1
    assert rights["legally_cleared_for_release"] is False

    fin = build_financial_summary(estimated_budget=200000.0, actual_spend=150000.0, currency="INR")
    assert fin["estimated_budget_label"] == "ESTIMATE"
    assert fin["over_budget"] is False
