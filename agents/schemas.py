"""Agent schemas for AQDI CINEMATICA 100-Agent Registry and Runtime."""

from typing import Any
from pydantic import BaseModel, Field


class AgentProfile(BaseModel):
    """Complete specification for a specialized filmmaking agent."""

    id: str
    number: int
    name: str
    department: str
    description: str
    responsibilities: list[str]
    system_instructions: str
    required_skills: list[str]
    optional_skills: list[str] = Field(default_factory=list)
    input_schema: dict[str, Any]
    output_schema: dict[str, Any]
    tool_permissions: list[str]
    model_requirements: dict[str, Any]
    workflow_definitions: list[str]
    evaluation_criteria: list[str]
    version: str = "1.0.0"
    safety_requirements: list[str] = Field(default_factory=list)


class AgentTaskRequest(BaseModel):
    """Execution request dispatched to a specialist agent."""

    agent_id: str
    project_id: str | None = None
    task: str
    inputs: dict[str, Any] = Field(default_factory=dict)
    require_approval: bool = False


class AgentTaskResult(BaseModel):
    """Structured result returned by an agent execution."""

    agent_id: str
    agent_name: str
    department: str
    status: str
    outputs: dict[str, Any]
    skills_invoked: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    requires_human_approval: bool = False
