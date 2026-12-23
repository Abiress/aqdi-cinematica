"""Agent Registry and Multi-Agent Runtime for AQDI CINEMATICA."""

from functools import lru_cache
from typing import Any

from agents.catalogue import AGENT_CATALOGUE
from agents.schemas import AgentProfile, AgentTaskRequest, AgentTaskResult
from core.security import record_audit_event


class AgentRegistry:
    """Registry of all 100 specialized filmmaking agents."""

    def __init__(self, profiles: list[AgentProfile] | None = None) -> None:
        items = profiles or AGENT_CATALOGUE
        self._by_id: dict[str, AgentProfile] = {a.id: a for a in items}
        self._by_name: dict[str, AgentProfile] = {a.name.lower(): a for a in items}

    def list_all(self, department: str | None = None) -> list[AgentProfile]:
        agents = list(self._by_id.values())
        if department:
            dept_lower = department.lower()
            agents = [a for a in agents if a.department.lower() == dept_lower]
        return sorted(agents, key=lambda a: a.number)

    def get(self, agent_id_or_name: str) -> AgentProfile | None:
        key = agent_id_or_name.strip()
        if key in self._by_id:
            return self._by_id[key]
        return self._by_name.get(key.lower())

    def search(self, query: str) -> list[AgentProfile]:
        q = query.strip().lower()
        return [
            a
            for a in self.list_all()
            if q in a.name.lower()
            or q in a.department.lower()
            or q in a.description.lower()
            or any(q in s for s in a.required_skills)
        ]

    def count(self) -> int:
        return len(self._by_id)


class AgentRuntime:
    """Executes domain-specific workflows for specialized filmmaking agents."""

    def __init__(self, registry: AgentRegistry | None = None) -> None:
        self.registry = registry or get_agent_registry()

    def execute(self, request: AgentTaskRequest, database_url: str | None = None) -> AgentTaskResult:
        profile = self.registry.get(request.agent_id)
        if not profile:
            raise ValueError(f"Agent '{request.agent_id}' not found in registry")

        outputs = self._dispatch_domain_task(profile, request)
        requires_approval = request.require_approval or any(
            kw in " ".join(profile.safety_requirements).lower()
            for kw in ("human approval", "consent")
        )

        record_audit_event(
            actor=profile.id,
            action="agent_executed",
            resource=request.task[:120],
            project_id=request.project_id,
            details={"department": profile.department, "skills": profile.required_skills},
            database_url=database_url,
        )

        return AgentTaskResult(
            agent_id=profile.id,
            agent_name=profile.name,
            department=profile.department,
            status="completed",
            outputs=outputs,
            skills_invoked=profile.required_skills,
            requires_human_approval=requires_approval,
        )

    def _dispatch_domain_task(self, profile: AgentProfile, request: AgentTaskRequest) -> dict[str, Any]:
        """Route execution to real domain logic based on agent department and role."""
        inputs = request.inputs
        dept = profile.department

        if profile.number in (3, 19, 26, 91):
            from research.engine import search_web_and_archives
            return search_web_and_archives(
                query=inputs.get("query", request.task),
                domain=dept,
                allow_network=bool(inputs.get("allow_network", False)),
            )

        if dept == "Creative development":
            from creative.engine import develop_concept
            return develop_concept(
                title=inputs.get("title", "Untitled Film"),
                premise=inputs.get("premise", request.task),
                genre=inputs.get("genre", "Drama"),
                agent_name=profile.name,
            )

        if dept == "Screenwriting":
            from story.engine import generate_fountain_screenplay
            fountain = generate_fountain_screenplay(
                title=inputs.get("title", "Untitled Film"),
                author=inputs.get("author", "Filmmaker"),
                premise=inputs.get("premise", request.task),
                scenes=inputs.get("scenes"),
            )
            return {"format": "fountain", "screenplay": fountain}

        if dept == "Characters and worldbuilding":
            from universe.engine import build_character_profile
            return build_character_profile(
                name=inputs.get("character_name", "Protagonist"),
                role=inputs.get("role", "Lead"),
                arc=inputs.get("arc", request.task),
            )

        if profile.number in (40, 74, 75):
            from animation.threejs_engine import build_threejs_scene_spec
            return build_threejs_scene_spec(
                scene_id=inputs.get("scene_id", "SC_001"),
                title=inputs.get("title", request.task),
            )

        if dept == "Direction and cinematography":
            from directing.engine import generate_shot_list
            shots = generate_shot_list(
                scene_id=inputs.get("scene_id", "SC_001"),
                scene_heading=inputs.get("scene_heading", "INT. STUDIO - NIGHT"),
                action_summary=inputs.get("action_summary", request.task),
            )
            return {"scene_id": inputs.get("scene_id", "SC_001"), "shots": shots}

        if dept == "Production management":
            from production.engine import calculate_production_schedule
            return calculate_production_schedule(
                scenes=inputs.get("scenes", [{"scene_id": "SC_001", "location": "Studio", "pages": 2.0, "cast": ["Lead"]}]),
                currency=inputs.get("currency", "INR"),
            )

        if dept == "VFX, animation and editing" and profile.number in (78, 79):
            from editing.engine import build_otio_timeline_summary
            return build_otio_timeline_summary(
                title=inputs.get("title", "Rough Cut"),
                clips=inputs.get("clips", []),
                fps=float(inputs.get("fps", 24.0)),
            )

        if dept == "Sound and music":
            from audio.engine import build_sound_design_plan
            return build_sound_design_plan(
                scene_id=inputs.get("scene_id", "SC_001"),
                mood=inputs.get("mood", request.task),
            )

        if dept == "Legal, marketing and distribution":
            if profile.number == 99:
                from release.platforms import prepare_platform_release
                return prepare_platform_release(
                    platform_id=inputs.get("platform", "youtube"),
                    title=inputs.get("title", "Untitled Film"),
                    description=inputs.get("description", request.task),
                    qc_passed=bool(inputs.get("qc_passed", False)),
                    human_approved=bool(inputs.get("human_approved", False)),
                )
            if profile.number == 100:
                return {
                    "qc_checklist": [
                        "resolution_check",
                        "aspect_ratio_check",
                        "frame_rate_check",
                        "audio_loudness_ebu_r128",
                        "subtitle_sync_check",
                        "credits_verification",
                    ],
                    "status": "ready_for_ffprobe_validation",
                }
            from distribution.engine import build_distribution_plan
            return build_distribution_plan(
                title=inputs.get("title", "Untitled Film"),
                format_type=inputs.get("format", "short_film"),
            )

        return {
            "agent": profile.name,
            "department": dept,
            "workflow_executed": profile.workflow_definitions,
            "task_summary": request.task,
            "evaluation_criteria": profile.evaluation_criteria,
        }


@lru_cache(maxsize=1)
def get_agent_registry() -> AgentRegistry:
    return AgentRegistry()
