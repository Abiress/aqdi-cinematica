"""Versioned FastAPI REST API (`/api/v1/*`) for AQDI CINEMATICA."""

from pathlib import Path
from typing import Any
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from agents.orchestrator import CrewOrchestrator
from agents.runtime import get_agent_registry
from core.config import get_settings
from core.models import ProjectCreate
from core.project_service import create_project, get_project, list_projects
from creative.engine import develop_concept
from distribution.engine import build_distribution_plan
from editing.engine import export_otio_file
from media.engine import ingest_media_file, verify_media_integrity
from production.engine import breakdown_script, calculate_production_schedule
from providers.registry import ModelClass, ModelRegion, get_provider_registry
from quality.engine import run_quality_audit
from release.platforms import list_release_platforms, prepare_platform_release
from research.engine import search_web_and_archives
from animation.threejs_engine import build_threejs_scene_spec, export_threejs_html
from animation.offline_renderer import render_offline_animation_mp4
from skills.engine import get_skill_engine
from story.engine import generate_fountain_screenplay
from storyboard.engine import generate_storyboard_panels
from universe.engine import LivingFilmUniverse, UniverseEntity, build_character_profile


def verify_auth(authorization: str | None = Header(default=None)) -> None:
    """Enforce bearer token when CINEMATICA_API_AUTH_TOKEN is configured."""
    token = get_settings().cinematica_api_auth_token.strip()
    if not token:
        return
    if not authorization or authorization != f"Bearer {token}":
        raise HTTPException(status_code=401, detail="Invalid or missing Bearer token")


app = FastAPI(
    title="AQDI CINEMATICA API",
    description="The Open Filmmaking Intelligence & Production Ecosystem — Versioned REST API.",
    version="1.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class SkillInstallRequest(BaseModel):
    skill_id: str


class ModelConfigureRequest(BaseModel):
    provider_id: str
    base_url: str | None = None
    models: list[str] | None = None


class IdeaRequest(BaseModel):
    title: str
    premise: str
    genre: str = "Drama"


class ScreenplayRequest(BaseModel):
    title: str
    author: str = "Filmmaker"
    premise: str = ""
    scenes: list[dict[str, Any]] | None = None


class CharacterRequest(BaseModel):
    name: str
    role: str = "Lead"
    arc: str = ""


class ContinuityCheckRequest(BaseModel):
    entities: list[dict[str, Any]] = Field(default_factory=list)
    scene: dict[str, Any]


class StoryboardRequest(BaseModel):
    scene_id: str = "SC_001"
    shots: list[dict[str, Any]]
    output_dir: str | None = None


class ProductionRequest(BaseModel):
    scenes: list[dict[str, Any]]
    currency: str = "INR"


class MediaIngestRequest(BaseModel):
    source_path: str
    vault_dir: str = "./.cinematica_runtime/vault"
    scene_id: str = "SC_001"
    shot_id: str = "SH_001"
    take: int = 1


class MediaVerifyRequest(BaseModel):
    file_path: str
    expected_sha256: str


class TimelineExportRequest(BaseModel):
    title: str = "Rough Cut"
    clips: list[dict[str, Any]]
    output_path: str = "./.cinematica_runtime/timeline.otio"
    fps: float = 24.0


class QualityAuditRequest(BaseModel):
    media_path: str


@app.get("/api/v1/health")
def health() -> dict[str, Any]:
    return {"status": "ok", "service": "aqdi-cinematica", "version": "1.1.0"}


@app.get("/api/v1/projects", dependencies=[Depends(verify_auth)])
def api_list_projects():
    return list_projects()


@app.post("/api/v1/projects", dependencies=[Depends(verify_auth)])
def api_create_project(payload: ProjectCreate):
    return create_project(payload)


@app.get("/api/v1/projects/{project_id}", dependencies=[Depends(verify_auth)])
def api_get_project(project_id: str):
    proj = get_project(project_id)
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found")
    return proj


@app.get("/api/v1/agents", dependencies=[Depends(verify_auth)])
def api_list_agents(department: str | None = None):
    return get_agent_registry().list_all(department=department)


class CrewOrchestrateRequest(BaseModel):
    title: str
    premise: str
    genre: str = "Drama"
    currency: str = "INR"
    project_id: str | None = None


@app.post("/api/v1/agents/orchestrate", dependencies=[Depends(verify_auth)])
def api_orchestrate_crew(req: CrewOrchestrateRequest):
    return CrewOrchestrator().run_crew_pipeline(
        title=req.title,
        premise=req.premise,
        genre=req.genre,
        currency=req.currency,
        project_id=req.project_id,
    )


@app.get("/api/v1/skills", dependencies=[Depends(verify_auth)])
def api_list_skills(category: str | None = None):
    return get_skill_engine().list_skills(category=category)


@app.post("/api/v1/skills/install", dependencies=[Depends(verify_auth)])
def api_install_skill(req: SkillInstallRequest):
    return get_skill_engine().install_skill(req.skill_id)


@app.get("/api/v1/models", dependencies=[Depends(verify_auth)])
def api_list_models(region: str | None = None):
    return get_provider_registry().list_providers(region=region)


@app.get("/api/v1/models/regions", dependencies=[Depends(verify_auth)])
def api_models_regions():
    return get_provider_registry().get_regions_summary()


class ModelRouteRequest(BaseModel):
    model_class: ModelClass = ModelClass.LANGUAGE
    prefer_local: bool = True
    region: ModelRegion | None = None
    language: str | None = None


@app.post("/api/v1/models/route", dependencies=[Depends(verify_auth)])
def api_route_model(req: ModelRouteRequest):
    return get_provider_registry().route_task(
        model_class=req.model_class,
        prefer_local=req.prefer_local,
        region=req.region,
        language=req.language,
    )


@app.post("/api/v1/models/configure", dependencies=[Depends(verify_auth)])
def api_configure_model(req: ModelConfigureRequest):
    return get_provider_registry().configure_provider(req.provider_id, req.base_url, req.models)


@app.post("/api/v1/story/ideas", dependencies=[Depends(verify_auth)])
def api_story_ideas(req: IdeaRequest):
    return develop_concept(title=req.title, premise=req.premise, genre=req.genre)


@app.post("/api/v1/story/screenplay", dependencies=[Depends(verify_auth)])
def api_story_screenplay(req: ScreenplayRequest):
    return {"format": "fountain", "screenplay": generate_fountain_screenplay(req.title, req.author, req.premise, req.scenes)}


@app.post("/api/v1/story/characters", dependencies=[Depends(verify_auth)])
def api_story_characters(req: CharacterRequest):
    return build_character_profile(req.name, req.role, req.arc)


@app.post("/api/v1/story/continuity/check", dependencies=[Depends(verify_auth)])
def api_story_continuity_check(req: ContinuityCheckRequest):
    univ = LivingFilmUniverse()
    for ent in req.entities:
        univ.register_entity(UniverseEntity(**ent))
    return univ.check_scene_continuity(req.scene)


@app.post("/api/v1/storyboard/generate", dependencies=[Depends(verify_auth)])
def api_storyboard_generate(req: StoryboardRequest):
    out_dir = Path(req.output_dir) if req.output_dir else None
    return generate_storyboard_panels(req.scene_id, req.shots, output_dir=out_dir)


@app.post("/api/v1/production/breakdown", dependencies=[Depends(verify_auth)])
def api_production_breakdown(req: ProductionRequest):
    return breakdown_script(req.scenes)


@app.post("/api/v1/production/schedule", dependencies=[Depends(verify_auth)])
def api_production_schedule(req: ProductionRequest):
    return calculate_production_schedule(req.scenes, currency=req.currency)


@app.post("/api/v1/media/ingest", dependencies=[Depends(verify_auth)])
def api_media_ingest(req: MediaIngestRequest):
    return ingest_media_file(
        Path(req.source_path), Path(req.vault_dir), scene_id=req.scene_id, shot_id=req.shot_id, take=req.take
    )


@app.post("/api/v1/media/verify", dependencies=[Depends(verify_auth)])
def api_media_verify(req: MediaVerifyRequest):
    return verify_media_integrity(Path(req.file_path), req.expected_sha256)


@app.post("/api/v1/timeline/export", dependencies=[Depends(verify_auth)])
def api_timeline_export(req: TimelineExportRequest):
    out = export_otio_file(req.title, req.clips, Path(req.output_path), fps=req.fps)
    return {"otio_path": out, "status": "exported"}


@app.post("/api/v1/quality/audit", dependencies=[Depends(verify_auth)])
def api_quality_audit(req: QualityAuditRequest):
    return run_quality_audit(Path(req.media_path))


@app.get("/api/v1/distribution/status", dependencies=[Depends(verify_auth)])
def api_distribution_status(title: str = "Untitled Film", format: str = "short_film"):
    return build_distribution_plan(title=title, format_type=format)


@app.get("/api/v1/system/status", dependencies=[Depends(verify_auth)])
def api_system_status():
    return {
        "status": "operational",
        "agents_registered": get_agent_registry().count(),
        "skills_registered": len(get_skill_engine().list_skills()),
        "providers_configured": len(get_provider_registry().list_providers()),
        "projects_count": len(list_projects()),
    }


class ResearchSearchRequest(BaseModel):
    query: str
    domain: str = "general"
    allow_network: bool = False


@app.post("/api/v1/research/search", dependencies=[Depends(verify_auth)])
def api_research_search(req: ResearchSearchRequest):
    return search_web_and_archives(req.query, domain=req.domain, allow_network=req.allow_network)


class ThreeJSRequest(BaseModel):
    scene_id: str = "SC_001"
    title: str = "Offline 3D Previz"
    output_html: str | None = None


@app.post("/api/v1/offline/threejs", dependencies=[Depends(verify_auth)])
def api_offline_threejs(req: ThreeJSRequest):
    spec = build_threejs_scene_spec(scene_id=req.scene_id, title=req.title)
    html_path = export_threejs_html(spec, Path(req.output_html)) if req.output_html else None
    return {"scene": spec, "html_path": html_path, "ai_used": False}


class OfflineAnimateRequest(BaseModel):
    title: str
    subtitle: str = "AQDI CINEMATICA Offline Studio"
    output_mp4: str = "./.cinematica_runtime/offline_anim.mp4"
    duration_sec: float = 2.0


@app.post("/api/v1/offline/animate", dependencies=[Depends(verify_auth)])
def api_offline_animate(req: OfflineAnimateRequest):
    return render_offline_animation_mp4(
        title=req.title,
        subtitle=req.subtitle,
        output_mp4=Path(req.output_mp4),
        duration_sec=req.duration_sec,
    )


@app.get("/api/v1/release/platforms", dependencies=[Depends(verify_auth)])
def api_release_platforms():
    return list_release_platforms()


class ReleasePrepareRequest(BaseModel):
    platform_id: str = "youtube"
    title: str
    description: str = ""
    tags: list[str] = Field(default_factory=list)
    qc_passed: bool = False
    human_approved: bool = False


@app.post("/api/v1/release/prepare", dependencies=[Depends(verify_auth)])
def api_release_prepare(req: ReleasePrepareRequest):
    return prepare_platform_release(
        platform_id=req.platform_id,
        title=req.title,
        description=req.description,
        tags=req.tags,
        qc_passed=req.qc_passed,
        human_approved=req.human_approved,
    )
