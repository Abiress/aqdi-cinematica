"""Provenance tracking for all creative, technical, and AI-assisted assets."""

import hashlib
from pathlib import Path
from core.database import ProvenanceRecord, get_session
from core.models import ProvenanceEntry


def compute_sha256(file_path: Path) -> str:
    """Compute SHA-256 checksum of a file in streaming chunks."""
    digest = hashlib.sha256()
    with file_path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def record_provenance(project_id: str, entry: ProvenanceEntry, database_url: str | None = None) -> ProvenanceEntry:
    """Persist asset provenance and licensing metadata."""
    with get_session(database_url) as session:
        existing = session.get(ProvenanceRecord, entry.asset_id)
        if existing:
            existing.license = entry.license
            existing.sha256 = entry.sha256
            existing.consent_verified = entry.consent_verified
            existing.notes = entry.notes
        else:
            rec = ProvenanceRecord(
                asset_id=entry.asset_id,
                project_id=project_id,
                asset_type=entry.asset_type,
                source_system=entry.source_system,
                model_or_tool=entry.model_or_tool,
                license=entry.license,
                sha256=entry.sha256,
                consent_verified=entry.consent_verified,
                created_by_agent=entry.created_by_agent,
                notes=entry.notes,
            )
            session.add(rec)
        session.commit()
    return entry
