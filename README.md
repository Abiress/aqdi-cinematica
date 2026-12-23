# AQDI CINEMATICA

**The Open Filmmaking Intelligence & Production Ecosystem — From the First Idea to the Final Release.**

[![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)](pyproject.toml)
[![Agents](https://img.shields.io/badge/Filmmaking_Agents-100-amber)](agents/catalogue.py)
[![Skills](https://img.shields.io/badge/Filmmaking_Skills-500-emerald)](skills/catalogue_data.py)
[![Pipeline](https://img.shields.io/badge/Pipeline-11_Stages-purple)](#11-stage-filmmaking-pipeline-flowchart)
[![Tests](https://img.shields.io/badge/Tests-512%2B_Passing-brightgreen)](tests/)
[![OpenTimelineIO](https://img.shields.io/badge/Timeline-OpenTimelineIO-orange)](editing/engine.py)
[![FFmpeg](https://img.shields.io/badge/Media-FFmpeg_%2F_FFprobe-007808)](media/engine.py)
[![Security](https://img.shields.io/badge/Security-Secret_Scanned_%26_Sandboxed-red)](SECURITY.md)

---

## What is AQDI CINEMATICA?

**AQDI CINEMATICA** (founded by **Abir Maheshwari** at **AQDI — Artificial Quantum Dyson Intelligence**) is an open-source, end-to-end **AI filmmaking, cinema production, and distribution ecosystem**.

Unlike single-purpose AI scriptwriters or video generators, AQDI CINEMATICA provides a complete, modular production infrastructure for **short films, feature films, documentaries, web series, animation, anime, commercials, music videos, VFX-heavy productions, and game cinematics**. From initial concept and Fountain/Final Draft screenwriting to Living Film Universe continuity, shot lists, storyboards, INR/multi-currency scheduling, FFmpeg media ingestion with SHA-256 verification, OpenTimelineIO editing, EBU R128 audio mastering, legal rights auditing, technical QC, and final release — every department is supported while **creative, legal, and financial control remains strictly with the filmmaker**.

---

## 11-Stage Filmmaking Pipeline Flowchart

```mermaid
flowchart LR
    A["1. IDEATION<br/>Idea, Genre, Logline, Pitch"] --> B["2. DEVELOPMENT<br/>Story, Universe, Research"]
    B --> C["3. SCREENWRITING<br/>Fountain / FDX, Continuity"]
    C --> D["4. PRE-PRODUCTION<br/>Breakdown, INR Budget, Schedule"]
    D --> E["5. CINEMATOGRAPHY<br/>Shot Lists, Lenses, Lighting"]
    E --> F["6. PRODUCTION<br/>Ingest, SHA-256, Proxies, DPR"]
    F --> G["7. VFX & ANIMATION<br/>Blender, Natron, ComfyUI, EXR"]
    G --> H["8. POST-PRODUCTION<br/>OTIO Edit, EBU R128 Audio, ACES"]
    H --> I["9. QUALITY CONTROL<br/>FFprobe, Loudness, Captions"]
    I --> J["10. DISTRIBUTION<br/>Festivals, Theatrical, OTT"]
    J --> K["11. RELEASE<br/>EPK, Deliverables, Human Gate"]
```

### Multi-Region AI Model Architecture (Local · Indian · World)

```mermaid
flowchart TB
    Task["Filmmaker / Agent Task"] --> Router["ProviderRegistry.route_task()"]
    Router --> Local["Local Models<br/>Ollama · llama.cpp · vLLM · HF · ComfyUI"]
    Router --> Indian["Indian & Indic AI<br/>Sarvam AI · Krutrim · AI4Bharat · BharatGen"]
    Router --> World["World / Global AI<br/>OpenAI · Gemini · Claude · Mistral · DeepSeek · Qwen · BFL · ElevenLabs"]
    Router --> Fallback["Deterministic Offline Filmmaking Engine<br/>(Zero-Cloud Local Fallback)"]
```

---

## Core Capabilities

- **100 Specialized Filmmaking Agents** across 10 departments ([`agents/`](agents/catalogue.py)): Creative Development, Screenwriting, Characters & Worldbuilding, Direction & Cinematography, Production Management, Art & Design, Production & Technical Operations, VFX/Animation/Editing, Sound & Music, and Legal/Marketing/Distribution.
- **500 Versioned Filmmaking Skills** across 20 categories ([`skills/`](skills/catalogue_data.py)) with progressive discovery (`index.json` → `SKILL.md` → `scripts/run.py`).
- **Local, Indian & World AI Model APIs** ([`providers/registry.py`](providers/registry.py)): Filter by region (`local`, `indian`, `world`), detect local servers, and route tasks with deterministic offline fallback.
- **Living Film Universe** ([`universe/engine.py`](universe/engine.py)): Persistent knowledge graph with canon locking and scene-level continuity checks.
- **Real Media & Post-Production** ([`media/`](media/engine.py), [`editing/`](editing/engine.py), [`audio/`](audio/engine.py), [`quality/`](quality/engine.py)): FFmpeg/FFprobe ingestion, SHA-256 integrity verification, OpenTimelineIO (`.otio`) interchange, EBU R128 loudness normalization, and automated QC.
- **100% Offline 3D & Procedural Animation (Zero AI Required)** ([`animation/threejs_engine.py`](animation/threejs_engine.py), [`animation/offline_renderer.py`](animation/offline_renderer.py)): Standalone Three.js 3D WebGL previz scenes and procedural 2D motion-graphics MP4 + synthesized audio rendering via Pillow, NumPy, and FFmpeg.
- **Web Search & Research Dossiers** ([`research/engine.py`](research/engine.py)): Historical, scientific, and cultural research via Wikipedia/DuckDuckGo with deterministic offline dossier fallback.
- **YouTube & Multi-Platform Release** ([`release/platforms.py`](release/platforms.py)): Release manifest & deliverable preparation for YouTube, Vimeo, Instagram Reels, TikTok, OTT/Streaming, and FilmFreeway (human-approval gated).
- **Security, Consent & Human Approval Gates** ([`core/security.py`](core/security.py), [`casting/engine.py`](casting/engine.py)): Sandboxed path validation, secret scanning, audit logging, and mandatory human approval for publishing, contracts, finances, and biometric likeness.

---

## How to Use

### 1. Installation
```bash
git clone https://github.com/Abiress/aqdi-cinematica.git
cd aqdi-cinematica

python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

### 2. CLI Quick Start (`cinematica`)
```bash
# Verify Python, FFmpeg, FFprobe, 100 agents, and 500 skills
cinematica doctor

# Create a filmmaking project (defaults to INR currency)
cinematica project create --title "The Last Projectionist" --genre Drama --format short_film --currency INR

# Explore the 100 agents and 500 skills
cinematica agents list --department Screenwriting
cinematica skills search "shot list"
cinematica skills install shot-list-generation

# Inspect Local, Indian, and World AI providers
cinematica models list --region indian
cinematica models list --region local
cinematica models detect

# Generate storyboards, offline Three.js 3D previz, offline MP4 animation, and OTIO timeline
cinematica storyboard generate --scene-id SC_001 --out-dir ./out/storyboards
cinematica offline threejs --scene-id SC_001 --output ./out/previz.html
cinematica offline animate --title "The Last Projectionist" --output ./out/intro.mp4
cinematica timeline export --title "Rough Cut" --output ./out/rough_cut.otio

# Research & multi-platform release preparation (YouTube, Vimeo, OTT, FilmFreeway)
cinematica research search "35mm film preservation"
cinematica release platforms
cinematica release prepare --platform youtube --title "The Last Projectionist"
cinematica security audit
```

### 3. Start the REST API (`/api/v1/*`)
```bash
uvicorn interfaces.api.app:app --host 127.0.0.1 --port 8000 --reload
# OpenAPI Swagger UI: http://127.0.0.1:8000/docs
```

Key Model & Production Endpoints:
- `GET /api/v1/health` — Service health
- `GET /api/v1/models?region=local|indian|world` — List AI providers by region
- `GET /api/v1/models/regions` — Grouped Local, Indian, and World provider summary
- `POST /api/v1/models/route` — Route a task by `model_class`, `region`, and `language`
- `POST /api/v1/projects` — Create a project
- `POST /api/v1/story/screenplay` — Generate Fountain screenplay
- `POST /api/v1/storyboard/generate` — Generate shot-linked storyboard panels
- `POST /api/v1/media/ingest` & `POST /api/v1/media/verify` — Ingest & verify SHA-256 checksums
- `POST /api/v1/timeline/export` — Export `.otio` timeline
- `POST /api/v1/quality/audit` — Run FFprobe technical QC

### 4. Run the End-to-End Short Film Example
```bash
python examples/short_film_pipeline.py
```

### 5. Launch the Web Dashboard (React + TypeScript + Tailwind CSS)
```bash
cd interfaces/web
npm install
npm run dev
```

---

## Testing & Verification
```bash
pytest tests/ skills/
cinematica security audit
```

## License
Original code is licensed under the **Apache License 2.0** ([LICENSE](LICENSE)). Third-party dependencies and external tool integrations are documented in [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md).
