"""Tests for Research/Web Search, Offline Three.js/2D Animation, and YouTube/Platform Release."""

from fastapi.testclient import TestClient
from agents.runtime import AgentRuntime
from agents.schemas import AgentTaskRequest
from animation.offline_renderer import render_offline_animation_mp4
from animation.threejs_engine import build_threejs_scene_spec, export_threejs_html
from interfaces.api.app import app
from quality.engine import run_quality_audit
from release.platforms import list_release_platforms, prepare_platform_release
from research.engine import build_research_dossier, search_web_and_archives


def test_research_and_offline_dossier():
    res = search_web_and_archives("35mm celluloid film", domain="Historical", allow_network=False)
    assert res["mode"] == "offline_fallback"
    assert res["citations_count"] == 1
    dossier = build_research_dossier("Cinema History", ["Lumiere Brothers", "Technicolor"], allow_network=False)
    assert len(dossier["entries"]) == 2


def test_offline_threejs_and_procedural_mp4(tmp_path):
    spec = build_threejs_scene_spec("SC_001", "Offline 3D Previz")
    html_path = export_threejs_html(spec, tmp_path / "previz.html")
    assert "three@0.170.0" in open(html_path, encoding="utf-8").read()

    mp4_path = tmp_path / "intro.mp4"
    anim = render_offline_animation_mp4("AQDI CINEMATICA", "Zero-AI Offline Studio", mp4_path, duration_sec=1.0)
    assert anim["ai_used"] is False
    assert anim["status"] == "rendered_offline"

    qc = run_quality_audit(mp4_path, min_width=1280, min_height=720, expected_fps=24.0)
    assert qc["passed"] is True


def test_youtube_and_platform_release_connectors():
    platforms = list_release_platforms()
    ids = {p["platform_id"] for p in platforms}
    assert {"youtube", "vimeo", "instagram_reels", "tiktok", "ott_streaming", "filmfreeway"}.issubset(ids)

    yt = prepare_platform_release(
        platform_id="youtube",
        title="The Last Projectionist",
        description="Official Short Film",
        qc_passed=True,
        human_approved=True,
    )
    assert yt["youtube_api_payload"]["snippet"]["title"] == "The Last Projectionist"
    assert yt["published"] is False  # Never claims published without live API confirmation


def test_agents_and_api_for_research_offline_release(tmp_path):
    db_url = f"sqlite:///{tmp_path / 'agents.db'}"
    runtime = AgentRuntime()
    r1 = runtime.execute(AgentTaskRequest(agent_id="agent_003", task="Research 1960s Bombay cinema"), database_url=db_url)
    assert "results" in r1.outputs

    r2 = runtime.execute(AgentTaskRequest(agent_id="agent_040", task="3D previz scene"), database_url=db_url)
    assert r2.outputs["engine"] == "Three.js (Offline WebGL)"

    r3 = runtime.execute(
        AgentTaskRequest(agent_id="agent_099", task="Prepare YouTube release", inputs={"platform": "youtube", "title": "Echoes"}),
        database_url=db_url,
    )
    assert r3.outputs["platform_id"] == "youtube"

    client = TestClient(app)
    assert client.post("/api/v1/research/search", json={"query": "Dadasaheb Phalke"}).status_code == 200
    assert client.post("/api/v1/offline/threejs", json={"scene_id": "SC_001"}).status_code == 200
    assert client.get("/api/v1/release/platforms").status_code == 200
    assert client.post("/api/v1/release/prepare", json={"platform_id": "youtube", "title": "Echoes"}).status_code == 200
