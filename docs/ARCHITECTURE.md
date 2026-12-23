# AQDI CINEMATICA Architecture (v1.1.0)

## 1. Modular Production Engines
- `core/`: Settings (`CinematicaSettings`), SQLAlchemy persistence (SQLite local / PostgreSQL production), project lifecycle (`create_project`, `advance_stage`), SHA-256 provenance, sandboxed path validation, secret scanning, audit logs, and human approval gates.
- `agents/`: 100 specialized agents across 10 departments (`agents/catalogue.py`) + multi-agent runtime (`agents/runtime.py`) that dispatches domain tasks to real engines.
- `skills/`: 500 versioned skills across 20 categories (`skills/catalogue_data.py`) with progressive discovery (`index.json` -> `SKILL.md` -> `scripts/run.py`) and SQLite install/activation state.
- `providers/`: Model-independent AI routing across **Local** (Ollama, llama.cpp, vLLM, Hugging Face, ComfyUI), **Indian** (Sarvam AI, Ola Krutrim, AI4Bharat, BharatGen), and **World** (OpenAI, Gemini, Anthropic, OpenRouter, Mistral, DeepSeek, Qwen, BFL FLUX, ElevenLabs) providers with deterministic offline fallback.
- `research/`: Web search (Wikipedia/DuckDuckGo) & multi-question research dossiers with offline fallback.
- `creative/`, `story/`, `universe/`: Concept development, Fountain & Final Draft (`.fdx`) screenplays, and Living Film Universe canon-locked continuity graph.
- `directing/`, `storyboard/`, `production/`, `casting/`, `design/`: Shot lists, PNG storyboard previz, INR/multi-currency scheduling, biometric/likeness consent enforcement, art manifests.
- `media/`, `vfx/`, `animation/`, `editing/`, `audio/`, `colour/`:
  - FFmpeg/FFprobe media ingestion, SHA-256 checksums, duplicate detection, and proxy generation.
  - 100% offline Three.js 3D previz (`animation/threejs_engine.py`) & procedural 2D MP4 + synthesized audio (`animation/offline_renderer.py`).
  - OpenTimelineIO (`.otio`) timeline export & FFmpeg rough-cut concatenation.
  - EBU R128 loudness normalization (`loudnorm`) & ACES/OpenColorIO metadata.
- `legal/`, `finance/`, `marketing/`, `distribution/`, `quality/`, `release/`: Rights checklists, estimate/actual separation, EPK/trailer plans, FFprobe QC, and YouTube/Vimeo/Reels/TikTok/OTT/FilmFreeway release connectors.

## 2. Interfaces
- **CLI**: `cinematica` (Typer + Rich)
- **REST API**: FastAPI `/api/v1/*` with OpenAPI docs and optional Bearer token authentication
- **Web Dashboard**: React + TypeScript + Tailwind CSS (`interfaces/web/`)
