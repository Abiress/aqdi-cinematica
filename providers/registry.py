"""Model-independent AI Provider Registry and Task Router for AQDI CINEMATICA."""

from enum import Enum
from functools import lru_cache
import os
from typing import Any
import httpx
from pydantic import BaseModel, Field

from core.config import get_settings


class ModelClass(str, Enum):
    LANGUAGE = "language"
    IMAGE = "image"
    VIDEO = "video"
    AUDIO = "audio"
    SPEECH_SYNTHESIS = "speech_synthesis"
    SPEECH_RECOGNITION = "speech_recognition"
    VOICE_CONVERSION = "voice_conversion"
    THREE_D = "3d"
    ANIMATION = "animation"
    VISION_LANGUAGE = "vision_language"


class ProviderSpec(BaseModel):
    id: str
    name: str
    kind: str  # "local" | "online"
    base_url: str
    supported_classes: list[ModelClass]
    supports_streaming: bool = True
    supports_structured_output: bool = True
    requires_api_key: bool = False
    api_key_env: str = ""
    license_note: str = "Verify individual model license and commercial rights before production use."
    available: bool = False
    models: list[str] = Field(default_factory=list)


class ProviderRegistry:
    """Discovers, configures, and routes across local and online AI providers."""

    def __init__(self) -> None:
        settings = get_settings()
        self._providers: dict[str, ProviderSpec] = {
            "ollama": ProviderSpec(
                id="ollama",
                name="Ollama (Local)",
                kind="local",
                base_url=settings.ollama_base_url,
                supported_classes=[ModelClass.LANGUAGE, ModelClass.VISION_LANGUAGE],
                license_note="Apache-2.0 runner; check per-model weights license.",
            ),
            "llamacpp": ProviderSpec(
                id="llamacpp",
                name="llama.cpp Server (Local)",
                kind="local",
                base_url=settings.llamacpp_base_url,
                supported_classes=[ModelClass.LANGUAGE],
                license_note="MIT runner; check GGUF model license.",
            ),
            "vllm": ProviderSpec(
                id="vllm",
                name="vLLM (Local)",
                kind="local",
                base_url=settings.vllm_base_url,
                supported_classes=[ModelClass.LANGUAGE, ModelClass.VISION_LANGUAGE],
                license_note="Apache-2.0 runner; check model weights license.",
            ),
            "huggingface": ProviderSpec(
                id="huggingface",
                name="Hugging Face Transformers (Local)",
                kind="local",
                base_url="local://transformers",
                supported_classes=[
                    ModelClass.LANGUAGE,
                    ModelClass.IMAGE,
                    ModelClass.AUDIO,
                    ModelClass.SPEECH_SYNTHESIS,
                ],
                supports_streaming=False,
                license_note="Check each Hugging Face model card license; never auto-download large weights without consent.",
            ),
            "comfyui": ProviderSpec(
                id="comfyui",
                name="ComfyUI Workflows (Local)",
                kind="local",
                base_url=settings.comfyui_base_url,
                supported_classes=[ModelClass.IMAGE, ModelClass.VIDEO, ModelClass.ANIMATION, ModelClass.THREE_D],
                supports_streaming=False,
                supports_structured_output=False,
                license_note="GPL-3.0 workflow runner; verify FLUX/Wan/LTX-Video model licenses.",
            ),
            "openai": ProviderSpec(
                id="openai",
                name="OpenAI API",
                kind="online",
                base_url="https://api.openai.com/v1",
                supported_classes=[ModelClass.LANGUAGE, ModelClass.IMAGE, ModelClass.VISION_LANGUAGE, ModelClass.SPEECH_SYNTHESIS, ModelClass.SPEECH_RECOGNITION],
                requires_api_key=True,
                api_key_env="OPENAI_API_KEY",
            ),
            "gemini": ProviderSpec(
                id="gemini",
                name="Google Gemini API",
                kind="online",
                base_url="https://generativelanguage.googleapis.com/v1beta",
                supported_classes=[ModelClass.LANGUAGE, ModelClass.VISION_LANGUAGE, ModelClass.IMAGE, ModelClass.VIDEO],
                requires_api_key=True,
                api_key_env="GEMINI_API_KEY",
            ),
            "anthropic": ProviderSpec(
                id="anthropic",
                name="Anthropic API",
                kind="online",
                base_url="https://api.anthropic.com/v1",
                supported_classes=[ModelClass.LANGUAGE, ModelClass.VISION_LANGUAGE],
                requires_api_key=True,
                api_key_env="ANTHROPIC_API_KEY",
            ),
            "openrouter": ProviderSpec(
                id="openrouter",
                name="OpenRouter API",
                kind="online",
                base_url="https://openrouter.ai/api/v1",
                supported_classes=[ModelClass.LANGUAGE, ModelClass.VISION_LANGUAGE],
                requires_api_key=True,
                api_key_env="OPENROUTER_API_KEY",
            ),
        }
        self._usage_log: list[dict[str, Any]] = []

    def list_providers(self) -> list[ProviderSpec]:
        self._refresh_env_availability()
        return list(self._providers.values())

    def _refresh_env_availability(self) -> None:
        for prov in self._providers.values():
            if prov.requires_api_key:
                prov.available = bool(os.environ.get(prov.api_key_env, "").strip())

    def detect_local_providers(self, timeout_seconds: float = 0.8) -> list[ProviderSpec]:
        """Probe local inference servers (Ollama, llama.cpp, vLLM, ComfyUI) without network leaks."""
        probes = {
            "ollama": "/api/tags",
            "llamacpp": "/health",
            "vllm": "/v1/models",
            "comfyui": "/system_stats",
        }
        for pid, path in probes.items():
            prov = self._providers[pid]
            try:
                resp = httpx.get(f"{prov.base_url.rstrip('/')}{path}", timeout=timeout_seconds)
                prov.available = resp.status_code < 400
                if pid == "ollama" and resp.status_code == 200:
                    data = resp.json()
                    prov.models = [m.get("name", "") for m in data.get("models", []) if m.get("name")]
            except Exception:
                prov.available = False
        return self.list_providers()

    def configure_provider(self, provider_id: str, base_url: str | None = None, models: list[str] | None = None) -> ProviderSpec:
        if provider_id not in self._providers:
            raise ValueError(f"Unknown provider '{provider_id}'")
        prov = self._providers[provider_id]
        if base_url:
            prov.base_url = base_url
        if models is not None:
            prov.models = models
        return prov

    def route_task(self, model_class: ModelClass, prefer_local: bool = True) -> dict[str, Any]:
        """Select best available provider for a model class, with deterministic offline fallback."""
        self._refresh_env_availability()
        candidates = [p for p in self._providers.values() if model_class in p.supported_classes]
        if prefer_local:
            candidates.sort(key=lambda p: (not p.available, p.kind != "local"))
        else:
            candidates.sort(key=lambda p: (not p.available, p.kind == "local"))

        selected = next((p for p in candidates if p.available), None)
        if selected:
            return {"provider_id": selected.id, "mode": selected.kind, "available": True, "fallback": False}
        return {
            "provider_id": "deterministic_local_engine",
            "mode": "offline",
            "available": True,
            "fallback": True,
            "note": "No external/local AI server active; using deterministic filmmaking engine.",
        }

    def record_usage(self, provider_id: str, model: str, tokens: int = 0, estimated_cost_usd: float = 0.0) -> None:
        self._usage_log.append({
            "provider_id": provider_id,
            "model": model,
            "tokens": tokens,
            "estimated_cost_usd": estimated_cost_usd,
        })

    def get_usage_summary(self) -> list[dict[str, Any]]:
        return list(self._usage_log)


@lru_cache(maxsize=1)
def get_provider_registry() -> ProviderRegistry:
    return ProviderRegistry()
