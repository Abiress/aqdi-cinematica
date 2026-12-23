"""SQLAlchemy persistence layer for AQDI CINEMATICA (SQLite local, PostgreSQL production)."""

from datetime import datetime, timezone
import json
from typing import Any
import uuid
from sqlalchemy import Boolean, Column, DateTime, String, Text, create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from core.config import get_settings


class Base(DeclarativeBase):
    pass


class ProjectRecord(Base):
    __tablename__ = "projects"

    id = Column(String(64), primary_key=True, default=lambda: f"proj_{uuid.uuid4().hex[:12]}")
    title = Column(String(200), nullable=False)
    logline = Column(Text, default="")
    format = Column(String(64), default="short_film")
    genre = Column(String(64), default="Drama")
    currency = Column(String(16), default="INR")
    current_stage = Column(String(64), default="IDEATION")
    director = Column(String(128), default="")
    producer = Column(String(128), default="")
    universe_id = Column(String(64), nullable=True)
    metadata_json = Column(Text, default="{}")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    def get_metadata(self) -> dict[str, Any]:
        return json.loads(self.metadata_json or "{}")


class AuditLogRecord(Base):
    __tablename__ = "audit_logs"

    id = Column(String(64), primary_key=True, default=lambda: f"aud_{uuid.uuid4().hex[:12]}")
    project_id = Column(String(64), nullable=True)
    actor = Column(String(128), nullable=False)
    action = Column(String(128), nullable=False)
    resource = Column(String(256), default="")
    status = Column(String(32), default="ok")
    details_json = Column(Text, default="{}")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class ApprovalGateRecord(Base):
    __tablename__ = "approval_gates"

    id = Column(String(64), primary_key=True, default=lambda: f"apr_{uuid.uuid4().hex[:12]}")
    project_id = Column(String(64), nullable=False)
    action_type = Column(String(64), nullable=False)
    description = Column(Text, nullable=False)
    requested_by = Column(String(128), nullable=False)
    status = Column(String(32), default="pending")
    decided_by = Column(String(128), nullable=True)
    decision_note = Column(Text, default="")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    decided_at = Column(DateTime, nullable=True)


class ProvenanceRecord(Base):
    __tablename__ = "provenance_records"

    asset_id = Column(String(128), primary_key=True)
    project_id = Column(String(64), nullable=False)
    asset_type = Column(String(64), nullable=False)
    source_system = Column(String(128), nullable=False)
    model_or_tool = Column(String(128), default="")
    license = Column(String(128), default="UNVERIFIED")
    sha256 = Column(String(128), default="")
    consent_verified = Column(Boolean, default=False)
    created_by_agent = Column(String(128), default="")
    notes = Column(Text, default="")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class SkillInstallRecord(Base):
    __tablename__ = "installed_skills"

    skill_id = Column(String(128), primary_key=True)
    version = Column(String(32), nullable=False)
    active = Column(Boolean, default=True)
    installed_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


_ENGINE_CACHE: dict[str, Any] = {}


def get_engine(database_url: str | None = None):
    url = database_url or get_settings().cinematica_database_url
    if url not in _ENGINE_CACHE:
        connect_args = {"check_same_thread": False} if url.startswith("sqlite") else {}
        engine = create_engine(url, connect_args=connect_args, future=True)
        Base.metadata.create_all(bind=engine)
        _ENGINE_CACHE[url] = engine
    return _ENGINE_CACHE[url]


def get_session(database_url: str | None = None) -> Session:
    engine = get_engine(database_url)
    SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)
    return SessionLocal()
