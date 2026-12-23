# AQDI CINEMATICA

**The Open Filmmaking Intelligence & Production Ecosystem**  
*From the First Idea to the Final Release.*

- **Founder**: Abir Maheshwari
- **Organization**: AQDI — Artificial Quantum Dyson Intelligence
- **Repository**: `aqdi-cinematica`
- **License**: Apache License 2.0 (see [LICENSE](LICENSE) and [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md))

---

## Core Principle
AI assists every filmmaking department, while **creative, legal, and financial control remains with the filmmaker**.

## Architecture Highlights
- **11-Stage Pipeline**: `IDEATION` → `DEVELOPMENT` → `SCREENWRITING` → `PRE-PRODUCTION` → `CINEMATOGRAPHY` → `PRODUCTION` → `VFX AND ANIMATION` → `POST-PRODUCTION` → `QUALITY CONTROL` → `DISTRIBUTION` → `RELEASE`.
- **100 Specialized Filmmaking Agents** across 10 departments (`agents/`).
- **500 Versioned Filmmaking Skills** across 20 categories with progressive discovery (`skills/`).
- **Model-Independent AI Providers** (`providers/`): Local (Ollama, llama.cpp, Hugging Face, vLLM, ComfyUI) + Online (OpenAI, Gemini, Anthropic, OpenRouter) with deterministic offline fallback.
- **Real Media & Timeline Engines**: FFmpeg/FFprobe ingestion, SHA-256 verification, EBU R128 loudness normalization, OpenTimelineIO (`.otio`) interchange, Fountain & Final Draft (`.fdx`) screenplay support, and automated QC.
- **Security & Governance**: Sandboxed path validation, secret scanning, audit logs, biometric/likeness consent enforcement, and human approval gates.

## Quick Start
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

cinematica doctor
cinematica agents list
cinematica skills search "shot list"
cinematica project create --title "The Last Projectionist" --genre Drama --currency INR
uvicorn interfaces.api.app:app --reload
```

## Testing & Security Audit
```bash
pytest
cinematica security audit
```
