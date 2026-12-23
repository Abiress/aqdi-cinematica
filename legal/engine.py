"""Legal & Rights Engine — Chain of title, clearances, and jurisdiction compliance."""

from typing import Any


def audit_rights_clearances(rights_items: list[dict[str, Any]], jurisdiction: str = "India") -> dict[str, Any]:
    """Audit rights clearances and flag unresolved items. Never claims automatic legal clearance."""
    unresolved = [r for r in rights_items if not r.get("cleared", False)]
    return {
        "jurisdiction": jurisdiction,
        "total_items": len(rights_items),
        "cleared_count": len(rights_items) - len(unresolved),
        "unresolved_count": len(unresolved),
        "unresolved_items": unresolved,
        "legally_cleared_for_release": False if unresolved else None,
        "disclaimer": "Automated checklist only. Final legal clearance requires qualified legal counsel sign-off.",
    }
