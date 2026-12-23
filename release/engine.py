"""Release Engine — Release-to-Revenue deliverables, manifest, and human-gated release."""

from typing import Any


def build_release_package(
    project_id: str,
    title: str,
    qc_passed: bool,
    human_approved: bool = False,
) -> dict[str, Any]:
    ready = qc_passed and human_approved
    return {
        "project_id": project_id,
        "title": title,
        "qc_passed": qc_passed,
        "human_approved": human_approved,
        "release_ready": ready,
        "status": "READY_FOR_RELEASE" if ready else "BLOCKED_PENDING_QC_OR_APPROVAL",
    }
