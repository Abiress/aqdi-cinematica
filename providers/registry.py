"""Model-independent AI Provider Registry and Task Router for AQDI CINEMATICA.

Supports Local, Indian (Indic/Regional), and World (Global) AI model ecosystems.
"""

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


class ModelRegion(str, Enum):
    LOCAL = "local"
    INDIAN = "indian"
    WORLD = "world"


class ProviderSpec(BaseModel):
    id: str
    name: str
    kind: str  # "local" | "online"
    region: ModelRegion = ModelRegion.WORLD
    base_url: str
    supported_classes: list[ModelClass]
    supported_languages: list[str] = Field(default_factory=lambda: ["en"])
    supports_streaming: bool = True
    supports_structured_output: bool = True
    requires_api_key: bool = False
    api_key_env: str = ""
    license_note: str = "Verify individual model license and commercial rights before production use."
    available: bool = False
    models: list[str] = Field(default_factory=list)


INDIC_LANGUAGES = ["hi", "ta", "te", "kn", "ml", "bn", "mr", "gu", "pa", "or", "en"]


class ProviderRegistry:
    """Discovers, configures, and routes across Local, Indian, and World AI providers."""

    def __init__(self) -> None:
        settings = get_settings()
        self._providers: dict[str, ProviderSpec] = {
            # --- LOCAL MODELS ---
            "ollama": ProviderSpec(
                id="ollama",
                name="Ollama (Local)",
                kind="local",
                region=ModelRegion.LOCAL,
                base_url=settings.ollama_base_url,
                supported_classes=[ModelClass.LANGUAGE, ModelClass.VISION_LANGUAGE],
                supported_languages=["en", "hi", "multilingual"],
                license_note="Apache-2.0 runner; check per-model weights license.",
            ),
            "llamacpp": ProviderSpec(
                id="llamacpp",
                name="llama.cpp Server (Local)",
                kind="local",
                region=ModelRegion.LOCAL,
                base_url=settings.llamacpp_base_url,
                supported_classes=[ModelClass.LANGUAGE],
                license_note="MIT runner; check GGUF model license.",
            ),
            "vllm": ProviderSpec(
                id="vllm",
                name="vLLM (Local)",
                kind="local",
                region=ModelRegion.LOCAL,
                base_url=settings.vllm_base_url,
                supported_classes=[ModelClass.LANGUAGE, ModelClass.VISION_LANGUAGE],
                license_note="Apache-2.0 runner; check model weights license.",
            ),
            "huggingface": ProviderSpec(
                id="huggingface",
                name="Hugging Face Transformers (Local)",
                kind="local",
                region=ModelRegion.LOCAL,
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
                region=ModelRegion.LOCAL,
                base_url=settings.comfyui_base_url,
                supported_classes=[ModelClass.IMAGE, ModelClass.VIDEO, ModelClass.ANIMATION, ModelClass.THREE_D],
                supports_streaming=False,
                supports_structured_output=False,
                license_note="GPL-3.0 workflow runner; verify FLUX/Wan/LTX-Video model licenses.",
            ),
            # --- INDIAN AI MODELS ---
            "sarvam": ProviderSpec(
                id="sarvam",
                name="Sarvam AI (India — Indic LLM, Dubbing & Voice)",
                kind="online",
                region=ModelRegion.INDIAN,
                base_url="https://api.sarvam.ai/v1",
                supported_classes=[
                    ModelClass.LANGUAGE,
                    ModelClass.SPEECH_SYNTHESIS,
                    ModelClass.SPEECH_RECOGNITION,
                ],
                supported_languages=INDIC_LANGUAGES,
                requires_api_key=True,
                api_key_env="SARVAM_API_KEY",
                models=["sarvam-m", "bulbul:v2", "saaras:v2"],
                license_note="Commercial API; verify Sarvam AI terms and voice consent before dubbing.",
            ),
            "krutrim": ProviderSpec(
                id="krutrim",
                name="Ola Krutrim AI (India)",
                kind="online",
                region=ModelRegion.INDIAN,
                base_url="https://cloud.olakrutrim.com/v1",
                supported_classes=[ModelClass.LANGUAGE, ModelClass.VISION_LANGUAGE],
                supported_languages=INDIC_LANGUAGES,
                requires_api_key=True,
                api_key_env="KRUTRIM_API_KEY",
                models=["Krutrim-spectre-v2", "Krutrim-2"],
                license_note="Commercial API; verify Krutrim Cloud terms.",
            ),
            "ai4bharat": ProviderSpec(
                id="ai4bharat",
                name="AI4Bharat Indic Suite (Local / Self-Hosted)",
                kind="local",
                region=ModelRegion.INDIAN,
                base_url="http://127.0.0.1:8090",
                supported_classes=[
                    ModelClass.LANGUAGE,
                    ModelClass.SPEECH_SYNTHESIS,
                    ModelClass.SPEECH_RECOGNITION,
                ],
                supported_languages=INDIC_LANGUAGES,
                models=["IndicTrans2", "IndicWhisper", "IndicTTS"],
                license_note="Open-source research models (MIT/CC-BY-4.0); verify per-model weights license.",
            ),
            "bharatgen": ProviderSpec(
                id="bharatgen",
                name="BharatGen Sovereign Indic AI",
                kind="online",
                region=ModelRegion.INDIAN,
                base_url="https://api.bharatgen.in/v1",
                supported_classes=[ModelClass.LANGUAGE, ModelClass.SPEECH_SYNTHESIS],
                supported_languages=INDIC_LANGUAGES,
                requires_api_key=True,
                api_key_env="BHARATGEN_API_KEY",
                models=["bharatgen-indic-llm"],
                license_note="Verify BharatGen API access and licensing terms.",
            ),
            # --- WORLD / GLOBAL AI MODELS ---
            "openai": ProviderSpec(
                id="openai",
                name="OpenAI API",
                kind="online",
                region=ModelRegion.WORLD,
                base_url="https://api.openai.com/v1",
                supported_classes=[
                    ModelClass.LANGUAGE,
                    ModelClass.IMAGE,
                    ModelClass.VISION_LANGUAGE,
                    ModelClass.SPEECH_SYNTHESIS,
                    ModelClass.SPEECH_RECOGNITION,
                ],
                requires_api_key=True,
                api_key_env="OPENAI_API_KEY",
                models=["gpt-4o", "gpt-image-1", "whisper-1"],
            ),
            "gemini": ProviderSpec(
                id="gemini",
                name="Google Gemini API",
                kind="online",
                region=ModelRegion.WORLD,
                base_url="https://generativelanguage.googleapis.com/v1beta",
                supported_classes=[ModelClass.LANGUAGE, ModelClass.VISION_LANGUAGE, ModelClass.IMAGE, ModelClass.VIDEO],
                requires_api_key=True,
                api_key_env="GEMINI_API_KEY",
                models=["gemini-2.5-pro", "gemini-2.5-flash", "veo-2"],
            ),
            "anthropic": ProviderSpec(
                id="anthropic",
                name="Anthropic Claude API",
                kind="online",
                region=ModelRegion.WORLD,
                base_url="https://api.anthropic.com/v1",
                supported_classes=[ModelClass.LANGUAGE, ModelClass.VISION_LANGUAGE],
                requires_api_key=True,
                api_key_env="ANTHROPIC_API_KEY",
                models=["claude-sonnet-4", "claude-opus-4"],
            ),
            "openrouter": ProviderSpec(
                id="openrouter",
                name="OpenRouter API",
                kind="online",
                region=ModelRegion.WORLD,
                base_url="https://openrouter.ai/api/v1",
                supported_classes=[ModelClass.LANGUAGE, ModelClass.VISION_LANGUAGE],
                requires_api_key=True,
                api_key_env="OPENROUTER_API_KEY",
            ),
            "mistral": ProviderSpec(
                id="mistral",
                name="Mistral AI (Europe)",
                kind="online",
                region=ModelRegion.WORLD,
                base_url="https://api.mistral.ai/v1",
                supported_classes=[ModelClass.LANGUAGE, ModelClass.VISION_LANGUAGE],
                requires_api_key=True,
                api_key_env="MISTRAL_API_KEY",
                models=["mistral-large-latest", "pixtral-large-latest"],
            ),
            "deepseek": ProviderSpec(
                id="deepseek",
                name="DeepSeek API",
                kind="online",
                region=ModelRegion.WORLD,
                base_url="https://api.deepseek.com/v1",
                supported_classes=[ModelClass.LANGUAGE],
                requires_api_key=True,
                api_key_env="DEEPSEEK_API_KEY",
                models=["deepseek-chat", "deepseek-reasoner"],
            ),
            "qwen": ProviderSpec(
                id="qwen",
                name="Qwen / Alibaba Cloud Model Studio",
                kind="online",
                region=ModelRegion.WORLD,
                base_url="https://dashscope-intl.aliyuncs.com/compatible-mode/v1",
                supported_classes=[ModelClass.LANGUAGE, ModelClass.VISION_LANGUAGE, ModelClass.VIDEO],
                requires_api_key=True,
                api_key_env="DASHSCOPE_API_KEY",
                models=["qwen-max", "qwen-vl-max", "wan2.1"],
            ),
            "bfl": ProviderSpec(
                id="bfl",
                name="Black Forest Labs (FLUX)",
                kind="online",
                region=ModelRegion.WORLD,
                base_url="https://api.bfl.ml/v1",
                supported_classes=[ModelClass.IMAGE],
                supports_streaming=False,
                requires_api_key=True,
                api_key_env="BFL_API_KEY",
                models=["flux-pro-1.1", "flux-dev"],
            ),
            "elevenlabs": ProviderSpec(
                id="elevenlabs",
                name="ElevenLabs (Voice & Dubbing)",
                kind="online",
                region=ModelRegion.WORLD,
                base_url="https://api.elevenlabs.io/v1",
                supported_classes=[ModelClass.SPEECH_SYNTHESIS, ModelClass.AUDIO, ModelClass.VOICE_CONVERSION],
                requires_api_key=True,
                api_key_env="ELEVENLABS_API_KEY",
                license_note="Voice cloning/conversion requires explicit actor consent record.",
            ),
        }
        self._usage_log: list[dict[str, Any]] = []

    def list_providers(self, region: ModelRegion | str | None = None) -> list[ProviderSpec]:
        self._refresh_env_availability()
        items = list(self._providers.values())
        if region:
            target = region.value if isinstance(region, ModelRegion) else str(region).lower()
            items = [p for p in items if p.region.value == target]
        return items

    def get_regions_summary(self) -> dict[str, Any]:
        """Return counts and provider IDs grouped by Local, Indian, and World regions."""
        self._refresh_env_availability()
        grouped: dict[str, list[dict[str, Any]]] = {"local": [], "indian": [], "world": []}
        for p in self._providers.values():
            grouped[p.region.value].append({
                "id": p.id,
                "name": p.name,
                "kind": p.kind,
                "available": p.available,
                "classes": [c.value for c in p.supported_classes],
                "languages": p.supported_languages,
            })
        return {
            "counts": {k: len(v) for k, v in grouped.items()},
            "regions": grouped,
        }

    def _refresh_env_availability(self) -> None:
        for prov in self._providers.values():
            if prov.requires_api_key:
                prov.available = bool(os.environ.get(prov.api_key_env, "").strip())

    def detect_local_providers(self, timeout_seconds: float = 0.8) -> list[ProviderSpec]:
        """Probe local inference servers (Ollama, llama.cpp, vLLM, ComfyUI, AI4Bharat) without network leaks."""
        probes = {
            "ollama": "/api/tags",
            "llamacpp": "/health",
            "vllm": "/v1/models",
            "comfyui": "/system_stats",
            "ai4bharat": "/health",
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

    def route_task(
        self,
        model_class: ModelClass,
        prefer_local: bool = True,
        region: ModelRegion | str | None = None,
        language: str | None = None,
    ) -> dict[str, Any]:
        """Select best available provider for a model class, region, and language with offline fallback."""
        self._refresh_env_availability()
        candidates = [p for p in self._providers.values() if model_class in p.supported_classes]
        if region:
            target = region.value if isinstance(region, ModelRegion) else str(region).lower()
            candidates = [p for p in candidates if p.region.value == target]
        if language:
            lang = language.lower()
            lang_matches = [p for p in candidates if lang in p.supported_languages or "multilingual" in p.supported_languages]
            if lang_matches:
                candidates = lang_matches

        if prefer_local:
            candidates.sort(key=lambda p: (not p.available, p.kind != "local"))
        else:
            candidates.sort(key=lambda p: (not p.available, p.kind == "local"))

        selected = next((p for p in candidates if p.available), None)
        if selected:
            return {
                "provider_id": selected.id,
                "region": selected.region.value,
                "mode": selected.kind,
                "available": True,
                "fallback": False,
            }
        return {
            "provider_id": "deterministic_local_engine",
            "region": "local",
            "mode": "offline",
            "available": True,
            "fallback": True,
            "candidates_checked": [c.id for c in candidates],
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
