"""End-to-end short film production example using AQDI CINEMATICA."""

from pathlib import Path
from core.models import ProjectCreate, ProductionFormat
from core.project_service import create_project
from creative.engine import develop_concept
from story.engine import generate_fountain_screenplay, validate_fountain_screenplay
from directing.engine import generate_shot_list
from production.engine import calculate_production_schedule
from editing.engine import export_otio_file


def run_example() -> None:
    proj = create_project(
        ProjectCreate(
            title="The Last Projectionist",
            genre="Drama",
            format=ProductionFormat.SHORT_FILM,
            currency="INR",
            director="Abir Maheshwari",
        )
    )
    concept = develop_concept(proj.title, "An aging projectionist restores a lost reel before the theatre closes.", proj.genre)
    script = generate_fountain_screenplay(proj.title, author="Abir Maheshwari", premise=concept["logline"])
    validation = validate_fountain_screenplay(script)
    shots = generate_shot_list("SC_001", "INT. FILM ARCHIVE - NIGHT", "Arjun threads the 35mm reel.")
    schedule = calculate_production_schedule([{"scene_id": "SC_001", "location": "Archive", "pages": 2.5, "cast": ["Arjun"]}])
    otio_path = export_otio_file(proj.title, [{"name": s["shot_id"], "duration_sec": s["duration_sec"]} for s in shots], Path("./.cinematica_runtime/example.otio"))
    print("Project:", proj.id, "| Script valid:", validation["valid"], "| OTIO:", otio_path, "| Budget:", schedule["budget_estimate"])


if __name__ == "__main__":
    run_example()
