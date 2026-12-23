"""Casting & Actor Management Engine with strict biometric/likeness consent enforcement."""

from typing import Any
from pydantic import BaseModel, Field


class ActorConsentRecord(BaseModel):
    actor_id: str
    actor_name: str
    role_name: str
    voice_cloning_permitted: bool = False
    digital_likeness_permitted: bool = False
    biometric_processing_permitted: bool = False
    signed_release_ref: str = ""


def verify_likeness_permission(consent: ActorConsentRecord, operation: str) -> dict[str, Any]:
    """Block biometric, voice cloning, or digital likeness operations without explicit consent."""
    op_map = {
        "voice_cloning": consent.voice_cloning_permitted,
        "digital_likeness": consent.digital_likeness_permitted,
        "biometric_processing": consent.biometric_processing_permitted,
    }
    if operation not in op_map:
        return {"permitted": True, "operation": operation}
    permitted = op_map[operation] and bool(consent.signed_release_ref.strip())
    return {
        "actor_id": consent.actor_id,
        "operation": operation,
        "permitted": permitted,
        "reason": "Explicit signed consent verified." if permitted else "BLOCKED: Missing explicit consent or signed release.",
    }
