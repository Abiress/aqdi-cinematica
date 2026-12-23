"""AQDI CINEMATICA 100-Agent Registry and Multi-Agent Runtime."""

from agents.catalogue import AGENT_CATALOGUE, DEPARTMENT_SUMMARY
from agents.orchestrator import CrewOrchestrator, CrewRunResult
from agents.runtime import AgentRegistry, AgentRuntime, get_agent_registry
from agents.schemas import AgentProfile, AgentTaskRequest, AgentTaskResult

__all__ = [
    "AGENT_CATALOGUE",
    "CrewOrchestrator",
    "CrewRunResult",
    "DEPARTMENT_SUMMARY",
    "AgentProfile",
    "AgentRegistry",
    "AgentRuntime",
    "AgentTaskRequest",
    "AgentTaskResult",
    "get_agent_registry",
]
