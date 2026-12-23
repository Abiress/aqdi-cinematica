"""Security, sandboxing, secret scanning, audit logging, and human approval gates."""

from datetime import datetime, timezone
import json
from pathlib import Path
import re
from typing import Any

from core.database import ApprovalGateRecord, AuditLogRecord, get_session
from core.models import ApprovalAction, ApprovalStatus


SECRET_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("OpenAI API Key", re.compile(r"sk-[A-Za-z0-9]{20,}")),
    ("GitHub Token", re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}")),
    ("AWS Access Key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("Private Key Block", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
    ("Google API Key", re.compile(r"AIza[0-9A-Za-z\-_]{35}")),
    ("Anthropic API Key", re.compile(r"sk-ant-[A-Za-z0-9\-_]{20,}")),
]

FORBIDDEN_FILENAMES = {
    ".env",
    ".env.local",
    ".env.production",
    "id_rsa",
    "id_ed25519",
}


def validate_sandbox_path(target_path: Path, workspace_root: Path) -> Path:
    """Ensure target_path resolves inside workspace_root to prevent path traversal."""
    resolved_root = workspace_root.resolve()
    resolved_target = target_path.resolve()
    try:
        resolved_target.relative_to(resolved_root)
    except ValueError as exc:
        raise PermissionError(
            f"Sandbox violation: path '{resolved_target}' escapes workspace '{resolved_root}'"
        ) from exc
    return resolved_target


def record_audit_event(
    actor: str,
    action: str,
    resource: str = "",
    project_id: str | None = None,
    status: str = "ok",
    details: dict[str, Any] | None = None,
    database_url: str | None = None,
) -> str:
    """Persist an immutable audit log entry."""
    with get_session(database_url) as session:
        entry = AuditLogRecord(
            project_id=project_id,
            actor=actor,
            action=action,
            resource=resource,
            status=status,
            details_json=json.dumps(details or {}),
        )
        session.add(entry)
        session.commit()
        return entry.id


def request_human_approval(
    project_id: str,
    action_type: ApprovalAction,
    description: str,
    requested_by: str,
    database_url: str | None = None,
) -> str:
    """Create a pending human approval gate for a high-impact production action."""
    with get_session(database_url) as session:
        gate = ApprovalGateRecord(
            project_id=project_id,
            action_type=action_type.value,
            description=description,
            requested_by=requested_by,
            status=ApprovalStatus.PENDING.value,
        )
        session.add(gate)
        session.commit()
        record_audit_event(
            actor=requested_by,
            action="approval_requested",
            resource=gate.id,
            project_id=project_id,
            details={"action_type": action_type.value, "description": description},
            database_url=database_url,
        )
        return gate.id


def decide_human_approval(
    gate_id: str,
    approved: bool,
    decided_by: str,
    note: str = "",
    database_url: str | None = None,
) -> ApprovalStatus:
    """Approve or reject a pending human approval gate."""
    with get_session(database_url) as session:
        gate = session.get(ApprovalGateRecord, gate_id)
        if not gate:
            raise ValueError(f"Approval gate '{gate_id}' not found")
        new_status = ApprovalStatus.APPROVED if approved else ApprovalStatus.REJECTED
        gate.status = new_status.value
        gate.decided_by = decided_by
        gate.decision_note = note
        gate.decided_at = datetime.now(timezone.utc)
        session.commit()
        record_audit_event(
            actor=decided_by,
            action=f"approval_{new_status.value}",
            resource=gate_id,
            project_id=gate.project_id,
            details={"note": note},
            database_url=database_url,
        )
        return new_status


def scan_directory_for_secrets(root: Path, ignore_dirs: set[str] | None = None) -> list[dict[str, Any]]:
    """Scan a directory tree for forbidden filenames and embedded secret patterns."""
    skip = ignore_dirs or {".git", ".venv", "venv", "node_modules", "__pycache__", ".cinematica_runtime"}
    findings: list[dict[str, Any]] = []

    for path in root.rglob("*"):
        if any(part in skip for part in path.parts):
            continue
        if not path.is_file():
            continue
        rel = str(path.relative_to(root))
        if path.name in FORBIDDEN_FILENAMES:
            findings.append({"file": rel, "type": "forbidden_file", "detail": f"Forbidden file: {path.name}"})
            continue
        if path.suffix.lower() in {".png", ".jpg", ".jpeg", ".mp4", ".mov", ".wav", ".mp3", ".exr", ".db", ".sqlite", ".pyc"}:
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for label, pattern in SECRET_PATTERNS:
            if pattern.search(text):
                findings.append({"file": rel, "type": "secret_pattern", "detail": f"Matched {label}"})
    return findings
