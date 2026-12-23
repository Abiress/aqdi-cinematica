"""AQDI CINEMATICA Command-Line Interface (`cinematica`)."""

import json
from pathlib import Path
import shutil
import sys
import typer
from rich.console import Console
from rich.table import Table

from agents.orchestrator import CrewOrchestrator
from agents.runtime import get_agent_registry
from core.config import get_settings
from core.models import ProductionFormat, ProjectCreate
from core.project_service import create_project, list_projects
from core.security import scan_directory_for_secrets
from directing.engine import generate_shot_list
from editing.engine import export_otio_file
from media.engine import ingest_media_file, verify_media_integrity
from production.engine import breakdown_script, calculate_production_schedule
from providers.registry import get_provider_registry
from quality.engine import run_quality_audit
from release.platforms import list_release_platforms, prepare_platform_release
from research.engine import search_web_and_archives
from animation.threejs_engine import build_threejs_scene_spec, export_threejs_html
from animation.offline_renderer import render_offline_animation_mp4
from skills.engine import get_skill_engine
from story.engine import validate_fountain_screenplay
from storyboard.engine import generate_storyboard_panels

app = typer.Typer(
    name="cinematica",
    help="AQDI CINEMATICA — The Open Filmmaking Intelligence & Production Ecosystem.",
    no_args_is_help=True,
)
projects_app = typer.Typer(help="List filmmaking projects.")
project_app = typer.Typer(help="Create and manage a filmmaking project.")
agents_app = typer.Typer(help="Inspect the 100 specialized filmmaking agents.")
skills_app = typer.Typer(help="Discover, search, and install from the 500 filmmaking skills.")
models_app = typer.Typer(help="Inspect and detect local/online AI providers.")
storyboard_app = typer.Typer(help="Generate storyboards and visual references.")
screenplay_app = typer.Typer(help="Validate and process screenplays.")
production_app = typer.Typer(help="Script breakdown and shooting schedules.")
media_app = typer.Typer(help="Ingest and verify camera/audio media.")
timeline_app = typer.Typer(help="Export OpenTimelineIO timelines.")
quality_app = typer.Typer(help="Technical quality control audits.")
security_app = typer.Typer(help="Secret scanning and security audits.")
research_app = typer.Typer(help="Web search and archival research (online + offline fallback).")
offline_app = typer.Typer(help="100% offline Three.js 3D previz & procedural animation (zero AI).")
release_app = typer.Typer(help="Multi-platform release connectors (YouTube, Vimeo, OTT, Festivals).")

app.add_typer(projects_app, name="projects")
app.add_typer(project_app, name="project")
app.add_typer(agents_app, name="agents")
app.add_typer(skills_app, name="skills")
app.add_typer(models_app, name="models")
app.add_typer(storyboard_app, name="storyboard")
app.add_typer(screenplay_app, name="screenplay")
app.add_typer(production_app, name="production")
app.add_typer(media_app, name="media")
app.add_typer(timeline_app, name="timeline")
app.add_typer(quality_app, name="quality")
app.add_typer(security_app, name="security")
app.add_typer(research_app, name="research")
app.add_typer(offline_app, name="offline")
app.add_typer(release_app, name="release")

console = Console()


@app.command()
def doctor() -> None:
    """Check Python, FFmpeg, OpenTimelineIO, Blender, agents, and skills health."""
    settings = get_settings()
    reg = get_agent_registry()
    skills = get_skill_engine()
    table = Table(title="AQDI CINEMATICA System Doctor")
    table.add_column("Component")
    table.add_column("Status")
    table.add_column("Detail")

    table.add_row("Python", "OK", sys.version.split()[0])
    table.add_row("FFmpeg", "OK" if shutil.which("ffmpeg") else "MISSING", shutil.which("ffmpeg") or "Not in PATH")
    table.add_row("FFprobe", "OK" if shutil.which("ffprobe") else "MISSING", shutil.which("ffprobe") or "Not in PATH")
    table.add_row("Blender", "OK" if shutil.which("blender") else "OPTIONAL", shutil.which("blender") or "Not installed")
    table.add_row("Agents Registered", "OK", str(reg.count()))
    table.add_row("Skills Registered", "OK", str(len(skills.list_skills())))
    table.add_row("Default Currency", "OK", settings.cinematica_default_currency)
    console.print(table)


@projects_app.command("list")
def projects_list() -> None:
    """List all filmmaking projects."""
    projs = list_projects()
    if not projs:
        console.print("No projects yet. Create one with: cinematica project create --title 'My Film'")
        return
    table = Table(title="Filmmaking Projects")
    table.add_column("ID")
    table.add_column("Title")
    table.add_column("Format")
    table.add_column("Stage")
    table.add_column("Currency")
    for p in projs:
        table.add_row(p.id, p.title, p.format.value, p.current_stage.value, p.currency)
    console.print(table)


@project_app.command("create")
def project_create(
    title: str = typer.Option(..., "--title", "-t"),
    logline: str = typer.Option("", "--logline"),
    genre: str = typer.Option("Drama", "--genre"),
    format: ProductionFormat = typer.Option(ProductionFormat.SHORT_FILM, "--format"),
    currency: str = typer.Option("INR", "--currency"),
    director: str = typer.Option("", "--director"),
) -> None:
    """Create a new filmmaking project."""
    proj = create_project(
        ProjectCreate(
            title=title,
            logline=logline,
            genre=genre,
            format=format,
            currency=currency,
            director=director,
        )
    )
    console.print(f"[green]Created project[/green] {proj.id}: {proj.title} ({proj.current_stage.value})")


@agents_app.command("list")
def agents_list(department: str | None = typer.Option(None, "--department", "-d")) -> None:
    """List registered filmmaking agents."""
    reg = get_agent_registry()
    items = reg.list_all(department=department)
    table = Table(title=f"AQDI CINEMATICA Agents ({len(items)})")
    table.add_column("ID")
    table.add_column("Name")
    table.add_column("Department")
    for a in items:
        table.add_row(a.id, a.name, a.department)
    console.print(table)


@agents_app.command("search")
def agents_search(query: str = typer.Argument(...)) -> None:
    """Search filmmaking agents by name, department, or skill."""
    items = get_agent_registry().search(query)
    for a in items:
        console.print(f"{a.id} | {a.name} ({a.department}) — {a.description}")


@agents_app.command("orchestrate")
def agents_orchestrate(
    title: str = typer.Option(..., "--title", "-t"),
    premise: str = typer.Option(..., "--premise", "-p"),
    genre: str = typer.Option("Drama", "--genre"),
    currency: str = typer.Option("INR", "--currency"),
) -> None:
    """Run the chained multi-agent filmmaking crew pipeline from idea to release manifest."""
    res = CrewOrchestrator().run_crew_pipeline(title=title, premise=premise, genre=genre, currency=currency)
    console.print(json.dumps(res.model_dump(), indent=2))


@skills_app.command("list")
def skills_list(category: str | None = typer.Option(None, "--category", "-c")) -> None:
    """List filmmaking skills (progressive discovery)."""
    items = get_skill_engine().list_skills(category=category)
    console.print(f"Total matching skills: {len(items)}")
    for s in items[:50]:
        status = "[installed]" if s.installed else ""
        console.print(f"{s.id} | {s.name} ({s.category}) {status}")
    if len(items) > 50:
        console.print(f"... and {len(items) - 50} more. Use --category or `cinematica skills search`.")


@skills_app.command("search")
def skills_search(query: str = typer.Argument(...)) -> None:
    """Search across all 500 filmmaking skills."""
    items = get_skill_engine().search_skills(query)
    for s in items:
        console.print(f"{s.id} | {s.slug} | {s.name} ({s.category})")


@skills_app.command("install")
def skills_install(skill_id: str = typer.Argument(...)) -> None:
    """Install and activate a filmmaking skill."""
    s = get_skill_engine().install_skill(skill_id)
    console.print(f"[green]Installed[/green] {s.id} ({s.slug}) v{s.version}")


@models_app.command("list")
def models_list(region: str | None = typer.Option(None, "--region", "-r", help="Filter by local, indian, or world")) -> None:
    """List configured AI providers and supported model classes (local, indian, world)."""
    for p in get_provider_registry().list_providers(region=region):
        classes = ", ".join(c.value for c in p.supported_classes)
        console.print(f"{p.id:12} | {p.region.value:6} | {p.kind:6} | available={p.available} | classes=[{classes}]")


@models_app.command("detect")
def models_detect() -> None:
    """Probe local AI inference servers (Ollama, llama.cpp, vLLM, ComfyUI)."""
    for p in get_provider_registry().detect_local_providers():
        if p.kind == "local":
            console.print(f"{p.id:12} | {p.base_url} | available={p.available} | models={p.models}")


@storyboard_app.command("generate")
def storyboard_generate(
    scene_id: str = typer.Option("SC_001", "--scene-id"),
    heading: str = typer.Option("INT. STUDIO - NIGHT", "--heading"),
    action: str = typer.Option("Protagonist examines the film canister.", "--action"),
    out_dir: Path = typer.Option(Path("./out/storyboards"), "--out-dir"),
) -> None:
    """Generate shot list and PNG storyboard reference panels."""
    shots = generate_shot_list(scene_id=scene_id, scene_heading=heading, action_summary=action)
    panels = generate_storyboard_panels(scene_id=scene_id, shots=shots, output_dir=out_dir)
    console.print(json.dumps(panels, indent=2))


@screenplay_app.command("validate")
def screenplay_validate(file: Path = typer.Argument(...)) -> None:
    """Validate a Fountain screenplay file."""
    text = file.read_text(encoding="utf-8")
    report = validate_fountain_screenplay(text)
    console.print(json.dumps(report, indent=2))
    if not report["valid"]:
        raise typer.Exit(code=1)


@production_app.command("breakdown")
def production_breakdown(script_json: Path = typer.Argument(...)) -> None:
    """Run script breakdown from a JSON scene list."""
    scenes = json.loads(script_json.read_text(encoding="utf-8"))
    console.print(json.dumps(breakdown_script(scenes), indent=2))


@production_app.command("schedule")
def production_schedule(
    script_json: Path = typer.Argument(...),
    currency: str = typer.Option("INR", "--currency"),
) -> None:
    """Calculate optimized shooting schedule and budget estimate."""
    scenes = json.loads(script_json.read_text(encoding="utf-8"))
    console.print(json.dumps(calculate_production_schedule(scenes, currency=currency), indent=2))


@media_app.command("ingest")
def media_ingest(
    source: Path = typer.Argument(...),
    vault: Path = typer.Option(Path("./.cinematica_runtime/vault"), "--vault"),
    scene_id: str = typer.Option("SC_001", "--scene-id"),
    shot_id: str = typer.Option("SH_001", "--shot-id"),
) -> None:
    """Ingest media into vault with SHA-256 checksum, FFprobe metadata, and proxy."""
    result = ingest_media_file(source, vault, scene_id=scene_id, shot_id=shot_id)
    console.print(json.dumps(result, indent=2))


@media_app.command("verify")
def media_verify(file: Path = typer.Argument(...), sha256: str = typer.Argument(...)) -> None:
    """Verify media file integrity against SHA-256 checksum."""
    result = verify_media_integrity(file, sha256)
    console.print(json.dumps(result, indent=2))
    if not result["verified"]:
        raise typer.Exit(code=1)


@timeline_app.command("export")
def timeline_export(
    title: str = typer.Option("Rough Cut", "--title"),
    output: Path = typer.Option(Path("./out/timeline.otio"), "--output"),
    clips_json: Path | None = typer.Option(None, "--clips-json"),
) -> None:
    """Export an OpenTimelineIO (.otio) timeline."""
    clips = json.loads(clips_json.read_text(encoding="utf-8")) if clips_json else [{"name": "Shot_01", "duration_sec": 4.0}]
    path = export_otio_file(title=title, clips=clips, output_path=output)
    console.print(f"[green]Exported OTIO timeline[/green] -> {path}")


@quality_app.command("audit")
def quality_audit(media_file: Path = typer.Argument(...)) -> None:
    """Run automated FFprobe quality control audit on a rendered master."""
    report = run_quality_audit(media_file)
    console.print(json.dumps(report, indent=2))
    if not report["passed"]:
        raise typer.Exit(code=1)


@security_app.command("audit")
def security_audit(root: Path = typer.Option(Path("."), "--root")) -> None:
    """Scan workspace for embedded secrets and forbidden files."""
    findings = scan_directory_for_secrets(root)
    if findings:
        console.print(f"[red]Security audit found {len(findings)} issue(s):[/red]")
        console.print(json.dumps(findings, indent=2))
        raise typer.Exit(code=1)
    console.print("[green]Security audit passed: 0 secrets or forbidden files detected.[/green]")


@research_app.command("search")
def research_search(
    query: str = typer.Argument(...),
    online: bool = typer.Option(False, "--online", help="Query Wikipedia/DuckDuckGo when network is available"),
) -> None:
    """Run research / web search with offline dossier fallback."""
    console.print(json.dumps(search_web_and_archives(query, allow_network=online), indent=2))


@offline_app.command("threejs")
def offline_threejs(
    scene_id: str = typer.Option("SC_001", "--scene-id"),
    title: str = typer.Option("Offline 3D Previz", "--title"),
    output: Path = typer.Option(Path("./out/threejs_previz.html"), "--output"),
) -> None:
    """Generate a standalone offline Three.js 3D scene HTML file (no AI required)."""
    spec = build_threejs_scene_spec(scene_id=scene_id, title=title)
    path = export_threejs_html(spec, output)
    console.print(f"[green]Exported offline Three.js 3D scene[/green] -> {path}")


@offline_app.command("animate")
def offline_animate(
    title: str = typer.Option("AQDI CINEMATICA", "--title"),
    subtitle: str = typer.Option("Offline Motion Graphics", "--subtitle"),
    output: Path = typer.Option(Path("./out/offline_anim.mp4"), "--output"),
    duration: float = typer.Option(2.0, "--duration"),
) -> None:
    """Render an offline 2D motion-graphics MP4 + synthesized audio (zero AI required)."""
    res = render_offline_animation_mp4(title=title, subtitle=subtitle, output_mp4=output, duration_sec=duration)
    console.print(json.dumps(res, indent=2))


@release_app.command("platforms")
def release_platforms() -> None:
    """List supported release platforms (YouTube, Vimeo, Reels, TikTok, OTT, FilmFreeway)."""
    console.print(json.dumps(list_release_platforms(), indent=2))


@release_app.command("prepare")
def release_prepare(
    platform: str = typer.Option("youtube", "--platform"),
    title: str = typer.Option(..., "--title"),
    description: str = typer.Option("", "--description"),
    qc_passed: bool = typer.Option(False, "--qc-passed"),
    human_approved: bool = typer.Option(False, "--human-approved"),
) -> None:
    """Prepare a platform release manifest (requires QC pass & human approval to publish)."""
    res = prepare_platform_release(
        platform_id=platform,
        title=title,
        description=description,
        qc_passed=qc_passed,
        human_approved=human_approved,
    )
    console.print(json.dumps(res, indent=2))


if __name__ == "__main__":
    app()
