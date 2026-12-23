"""Multi-Agent Crew Orchestrator & Handoff Bus for AQDI CINEMATICA v1.2."""

from typing import Any
from pydantic import BaseModel, Field

from agents.runtime import AgentRuntime
from agents.schemas import AgentTaskRequest, AgentTaskResult


DEFAULT_SHORT_FILM_CREW: list[tuple[str, str]] = [
    ("agent_001", "Develop core film concept and logline"),
    ("agent_003", "Research historical and thematic context"),
    ("agent_011", "Draft Fountain screenplay scenes"),
    ("agent_034", "Design technical shot list and lenses"),
    ("agent_040", "Build 3D Three.js previsualization blocking"),
    ("agent_043", "Calculate shooting schedule and INR budget"),
    ("agent_099", "Prepare YouTube & festival release manifest"),
]


class CrewRunResult(BaseModel):
    """Aggregated output of a multi-agent crew pipeline run."""

    title: str
    genre: str
    stages_completed: int
    requires_human_approval: bool
    steps: list[AgentTaskResult] = Field(default_factory=list)
    shared_context: dict[str, Any] = Field(default_factory=dict)


class CrewOrchestrator:
    """Chains specialized filmmaking agents with shared context handoffs."""

    def __init__(self, runtime: AgentRuntime | None = None) -> None:
        self.runtime = runtime or AgentRuntime()

    def run_crew_pipeline(
        self,
        title: str,
        premise: str,
        genre: str = "Drama",
        currency: str = "INR",
        project_id: str | None = None,
        crew: list[tuple[str, str]] | None = None,
        database_url: str | None = None,
    ) -> CrewRunResult:
        pipeline = crew or DEFAULT_SHORT_FILM_CREW
        context: dict[str, Any] = {
            "title": title,
            "premise": premise,
            "genre": genre,
            "currency": currency,
            "scene_id": "SC_001",
            "query": premise,
        }
        results: list[AgentTaskResult] = []
        any_approval = False

        for agent_id, task_desc in pipeline:
            res = self.runtime.execute(
                AgentTaskRequest(
                    agent_id=agent_id,
                    project_id=project_id,
                    task=task_desc,
                    inputs=dict(context),
                ),
                database_url=database_url,
            )
            results.append(res)
            any_approval = any_approval or res.requires_human_approval

            # Handoff structured outputs to downstream agents
            if "logline" in res.outputs:
                context["premise"] = res.outputs["logline"]
            if "screenplay" in res.outputs:
                context["screenplay"] = res.outputs["screenplay"]
            if "shots" in res.outputs:
                context["shots"] = res.outputs["shots"]

        return CrewRunResult(
            title=title,
            genre=genre,
            stages_completed=len(results),
            requires_human_approval=any_approval,
            steps=results,
            shared_context={k: v for k, v in context.items() if k != "screenplay"},
        )
