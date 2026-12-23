"""Core domain models and enums for AQDI CINEMATICA."""

from datetime import datetime, timezone
from enum import Enum
from typing import Any
from pydantic import BaseModel, Field


class PipelineStage(str, Enum):
    """The 11-stage idea-to-release filmmaking pipeline."""

    IDEATION = "IDEATION"
    DEVELOPMENT = "DEVELOPMENT"
    SCREENWRITING = "SCREENWRITING"
    PRE_PRODUCTION = "PRE-PRODUCTION"
    CINEMATOGRAPHY = "CINEMATOGRAPHY"
    PRODUCTION = "PRODUCTION"
    VFX_AND_ANIMATION = "VFX AND ANIMATION"
    POST_PRODUCTION = "POST-PRODUCTION"
    QUALITY_CONTROL = "QUALITY CONTROL"
    DISTRIBUTION = "DISTRIBUTION"
    RELEASE = "RELEASE"


class ProductionFormat(str, Enum):
    """Supported production formats."""

    SHORT_FILM = "short_film"
    FEATURE_FILM = "feature_film"
    DOCUMENTARY = "documentary"
    WEB_SERIES = "web_series"
    ANIMATION = "animation"
    ANIME = "anime"
    COMMERCIAL = "commercial"
    MUSIC_VIDEO = "music_video"
    EXPERIMENTAL = "experimental"
    VFX_HEAVY = "vfx_heavy"
    GAME_CINEMATICS = "game_cinematics"
    TELEVISION = "television"


class VerificationStatus(str, Enum):
    """Acceptance and implementation status markers."""

    REGISTERED = "REGISTERED"
    IMPLEMENTED = "IMPLEMENTED"
    TESTED = "TESTED"
    VERIFIED = "VERIFIED"
    BLOCKED = "BLOCKED"
    PLANNED = "PLANNED"


class ApprovalAction(str, Enum):
    """High-impact actions requiring explicit human filmmaker approval."""

    PUBLISHING = "publishing"
    DISTRIBUTION_SUBMISSION = "distribution_submission"
    FINANCIAL_COMMITMENT = "financial_commitment"
    CONTRACT_APPROVAL = "contract_approval"
    PUBLIC_UPLOAD = "public_upload"
    DESTRUCTIVE_OPERATION = "destructive_operation"
    EXTERNAL_ASSET_LICENSING = "external_asset_licensing"
    REAL_WORLD_PRODUCTION = "real_world_production"
    EXTERNAL_AI_UPLOAD = "external_ai_upload"
    BIOMETRIC_LIKENESS = "biometric_likeness"


class ApprovalStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class ProjectCreate(BaseModel):
    """Request model to create a new filmmaking project."""

    title: str = Field(..., min_length=1, max_length=200)
    logline: str = ""
    format: ProductionFormat = ProductionFormat.SHORT_FILM
    genre: str = "Drama"
    currency: str = "INR"
    director: str = ""
    producer: str = ""
    universe_id: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class ProjectSummary(BaseModel):
    """Public summary of a filmmaking project."""

    id: str
    title: str
    logline: str
    format: ProductionFormat
    genre: str
    currency: str
    current_stage: PipelineStage
    director: str
    producer: str
    universe_id: str | None = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    metadata: dict[str, Any] = Field(default_factory=dict)


class ProvenanceEntry(BaseModel):
    """Provenance and licensing record for any generated or imported asset."""

    asset_id: str
    asset_type: str
    source_system: str
    model_or_tool: str = ""
    license: str = "UNVERIFIED"
    sha256: str = ""
    consent_verified: bool = False
    created_by_agent: str = ""
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    notes: str = ""
