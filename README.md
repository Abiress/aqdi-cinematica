<div align="center">

# AQDI CINEMATICA

### The Open Filmmaking Intelligence & Production Ecosystem  
**From the First Idea to the Final Release.**

[![Version](https://img.shields.io/badge/Version-1.1.0-blue.svg)](CHANGELOG.md)
[![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)](pyproject.toml)
[![Agents](https://img.shields.io/badge/Filmmaking_Agents-100-amber)](agents/catalogue.py)
[![Skills](https://img.shields.io/badge/Filmmaking_Skills-500-emerald)](skills/catalogue_data.py)
[![AI Providers](https://img.shields.io/badge/AI_Providers-18_(Local%20%C2%B7%20Indian%20%C2%B7%20World)-indigo)](providers/registry.py)
[![Pipeline](https://img.shields.io/badge/Pipeline-11_Stages-purple)](#11-stage-filmmaking-pipeline-flowchart)
[![Tests](https://img.shields.io/badge/Tests-516_Passing-brightgreen)](tests/)
[![OpenTimelineIO](https://img.shields.io/badge/Timeline-OpenTimelineIO-orange)](editing/engine.py)
[![FFmpeg](https://img.shields.io/badge/Media-FFmpeg_%2F_FFprobe-007808)](media/engine.py)
[![Security](https://img.shields.io/badge/Security-Secret_Scanned_%26_Sandboxed-red)](SECURITY.md)

**AQDI CINEMATICA** (founded by **Abir Maheshwari** at **AQDI — Artificial Quantum Dyson Intelligence**) is an open-source, end-to-end **AI filmmaking, cinema production, and distribution ecosystem**. It unifies **100 specialist agents**, **500 versioned skills**, **Local · Indian · World AI model routing**, **100% offline Three.js 3D & procedural MP4 animation**, **FFmpeg / OpenTimelineIO post-production**, and **YouTube / multi-platform release workflows** — while keeping creative, legal, and financial authority strictly with the filmmaker.

</div>

---

## Screenshots (Full-Stack Live Run)

### Project Command Centre (React + TypeScript + Tailwind CSS)
![AQDI CINEMATICA Command Centre](docs/screenshots/dashboard-command-centre.png)

### Versioned REST API (`/api/v1/*` OpenAPI 3.1)
![AQDI CINEMATICA Swagger API](docs/screenshots/api-swagger-docs.png)

### 100% Offline Three.js 3D Previsualization (Zero AI Required)
![AQDI CINEMATICA Offline Three.js Previz](docs/screenshots/offline-threejs-previz.png)

---

## 11-Stage Filmmaking Pipeline Flowchart

```mermaid
flowchart LR
    A["1. IDEATION<br/>Idea, Genre, Logline, Pitch"] --> B["2. DEVELOPMENT<br/>Story, Universe, Research"]
    B --> C["3. SCREENWRITING<br/>Fountain / FDX, Continuity"]
    C --> D["4. PRE-PRODUCTION<br/>Breakdown, INR Budget, Schedule"]
    D --> E["5. CINEMATOGRAPHY<br/>Shot Lists, Lenses, Lighting"]
    E --> F["6. PRODUCTION<br/>Ingest, SHA-256, Proxies, DPR"]
    F --> G["7. VFX & ANIMATION<br/>Three.js, Blender, Natron, EXR"]
    G --> H["8. POST-PRODUCTION<br/>OTIO Edit, EBU R128 Audio, ACES"]
    H --> I["9. QUALITY CONTROL<br/>FFprobe, Loudness, Captions"]
    I --> J["10. DISTRIBUTION<br/>Festivals, Theatrical, OTT"]
    J --> K["11. RELEASE<br/>YouTube, Vimeo, EPK, Human Gate"]
```

### Multi-Region AI Model Architecture (Local · Indian · World)

```mermaid
flowchart TB
    Task["Filmmaker / Agent Task"] --> Router["ProviderRegistry.route_task()"]
    Router --> Local["Local Models (5)<br/>Ollama · llama.cpp · vLLM · HF · ComfyUI"]
    Router --> Indian["Indian & Indic AI (4)<br/>Sarvam AI · Krutrim · AI4Bharat · BharatGen"]
    Router --> World["World / Global AI (9)<br/>OpenAI · Gemini · Claude · Mistral · DeepSeek · Qwen · BFL · ElevenLabs"]
    Router --> Fallback["Deterministic Offline Filmmaking Engine<br/>(Zero-Cloud Local Fallback)"]
```

---

## Supported AI Providers (18 Providers across 3 Regions)

| Region | Providers | Key Capabilities |
| :--- | :--- | :--- |
| **Local** | `ollama`, `llamacpp`, `vllm`, `huggingface`, `comfyui` | Offline LLM, Vision-Language, FLUX/Wan/LTX-Video workflows, Coqui/AudioCraft |
| **Indian (Indic)** | `sarvam`, `krutrim`, `ai4bharat`, `bharatgen` | Hindi, Tamil, Telugu, Kannada, Malayalam, Bengali, Marathi, Gujarati, Punjabi, Odia |
| **World (Global)** | `openai`, `gemini`, `anthropic`, `openrouter`, `mistral`, `deepseek`, `qwen`, `bfl`, `elevenlabs` | Reasoning, Vision, Image/Video generation, Speech & Voice (consent-gated) |

---

## 100 Specialized Agents & 500 Versioned Skills

- **100 Agents across 10 Departments** ([`agents/catalogue.py`](agents/catalogue.py)): Creative Development (`1–10`), Screenwriting (`11–20`), Characters & Worldbuilding (`21–30`), Direction & Cinematography (`31–40`), Production Management (`41–50`), Art & Design (`51–60`), Production & Technical Operations (`61–70`), VFX, Animation & Editing (`71–80`), Sound & Music (`81–90`), Legal, Marketing & Distribution (`91–100`).
- **500 Skills across 20 Categories** ([`skills/catalogue_data.py`](skills/catalogue_data.py)): Progressive discovery (`index.json` → `SKILL.md` → `scripts/run.py`) with isolated schemas, references, examples, and unit tests per skill.
- **100% Offline Studio (Zero AI Required)**:
  - **Three.js 3D Previz** ([`animation/threejs_engine.py`](animation/threejs_engine.py)): Standalone WebGL 3D scene blocking & camera keyframes.
  - **Procedural MP4 + Audio Renderer** ([`animation/offline_renderer.py`](animation/offline_renderer.py)): Animated 2D motion-graphics MP4 + synthesized audio via Pillow, NumPy, and FFmpeg.
- **YouTube & Multi-Platform Release** ([`release/platforms.py`](release/platforms.py)): Release manifests and deliverable specs for **YouTube**, **Vimeo**, **Instagram Reels**, **TikTok**, **OTT/Streaming**, and **FilmFreeway** with mandatory QC + human approval gating.

---

## How to Use (Full Stack)

### 1. Installation
```bash
git clone https://github.com/Abiress/aqdi-cinematica.git
cd aqdi-cinematica

python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

### 2. Run the Full Stack (Backend API + React Dashboard)
```bash
# Terminal 1: FastAPI Backend (http://127.0.0.1:8000/docs)
uvicorn interfaces.api.app:app --host 127.0.0.1 --port 8000 --reload

# Terminal 2: React + Vite Dashboard (http://127.0.0.1:5173)
cd interfaces/web
npm install
npm run dev -- --host 127.0.0.1 --port 5173
```

### 3. CLI Quick Start (`cinematica`)
```bash
cinematica doctor
cinematica project create --title "The Last Projectionist" --genre Drama --format short_film --currency INR
cinematica agents list --department Screenwriting
cinematica skills search "shot list"
cinematica models list --region indian
cinematica research search "35mm film preservation"
cinematica offline threejs --scene-id SC_001 --output ./out/previz.html
cinematica offline animate --title "The Last Projectionist" --output ./out/intro.mp4
cinematica timeline export --title "Rough Cut" --output ./out/rough_cut.otio
cinematica release platforms
cinematica release prepare --platform youtube --title "The Last Projectionist"
cinematica security audit
```

---

## Testing, Architecture & Upgrade Plan
- **Run All 516 Tests**: `pytest tests/ skills/`
- **Architecture**: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- **Post-v1.1 Upgrade Plan**: [docs/UPGRADE_PLAN.md](docs/UPGRADE_PLAN.md)
- **Changelog & Roadmap**: [CHANGELOG.md](CHANGELOG.md) · [ROADMAP.md](ROADMAP.md)
- **License**: Apache License 2.0 ([LICENSE](LICENSE)) · Third-Party Licenses ([THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md))
