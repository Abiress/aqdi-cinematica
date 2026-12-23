"""Project lifecycle management service."""

from datetime import datetime, timezone
import json
from typing import Any

from core.database import ProjectRecord, get_session
from core.models import PipelineStage, ProductionFormat, ProjectCreate, ProjectSummary
from core.security import record_audit_event


def _to_summary(rec: ProjectRecord) -> ProjectSummary:
    return ProjectSummary(
        id=rec.id,
        title=rec.title,
        logline=rec.logline or "",
        format=ProductionFormat(rec.format),
        genre=rec.genre or "Drama",
        currency=rec.currency or "INR",
        current_stage=PipelineStage(rec.current_stage),
        director=rec.director or "",
        producer=rec.producer or "",
        universe_id=rec.universe_id,
        created_at=rec.created_at,
        updated_at=rec.updated_at,
        metadata=rec.get_metadata(),
    )


def create_project(payload: ProjectCreate, database_url: str | None = None) -> ProjectSummary:
    """Create and persist a new filmmaking project."""
    with get_session(database_url) as session:
        rec = ProjectRecord(
            title=payload.title,
            logline=payload.logline,
            format=payload.format.value,
            genre=payload.genre,
            currency=payload.currency,
            current_stage=PipelineStage.IDEATION.value,
            director=payload.director,
            producer=payload.producer,
            universe_id=payload.universe_id,
            metadata_json=json.dumps(payload.metadata),
        )
        session.add(rec)
        session.commit()
        session.refresh(rec)
        summary = _to_summary(rec)

    record_audit_event(
        actor=payload.director or payload.producer or "filmmaker",
        action="project_created",
        resource=summary.id,
        project_id=summary.id,
        details={"title": summary.title, "format": summary.format.value},
        database_url=database_url,
    )
    return summary


def list_projects(database_url: str | None = None) -> list[ProjectSummary]:
    """List all filmmaking projects ordered by creation time descending."""
    with get_session(database_url) as session:
        rows = session.query(ProjectRecord).order_by(ProjectRecord.created_at.desc()).all()
        return [_to_summary(r) for r in rows]


def get_project(project_id: str, database_url: str | None = None) -> ProjectSummary | None:
    """Retrieve a project by ID."""
    with get_session(database_url) as session:
        rec = session.get(ProjectRecord, project_id)
        return _to_summary(rec) if rec else None


def advance_stage(
    project_id: str,
    stage: PipelineStage,
    actor: str = "filmmaker",
    database_url: str | None = None,
) -> ProjectSummary:
    """Transition a project to a target pipeline stage."""
    with get_session(database_url) as session:
        rec = session.get(ProjectRecord, project_id)
        if not rec:
            raise ValueError(f"Project '{project_id}' not found")
        rec.current_stage = stage.value
        rec.updated_at = datetime.now(timezone.utc)
        session.commit()
        session.refresh(rec)
        summary = _to_summary(rec)

    record_audit_event(
        actor=actor,
        action="stage_updated",
        resource=project_id,
        project_id=project_id,
        details={"stage": stage.value},
        database_url=database_url,
    )
    return summary


def update_project_metadata(
    project_id: str,
    updates: dict[str, Any],
    database_url: str | None = None,
) -> ProjectSummary:
    """Merge metadata updates into a project record."""
    with get_session(database_url) as session:
        rec = session.get(ProjectRecord, project_id)
        if not rec:
            raise ValueError(f"Project '{project_id}' not found")
        meta = rec.get_metadata()
        meta.update(updates)
        rec.metadata_json = json.dumps(meta)
        rec.updated_at = datetime.now(timezone.utc)
        session.commit()
        session.refresh(rec)
        return _to_summary(rec)
