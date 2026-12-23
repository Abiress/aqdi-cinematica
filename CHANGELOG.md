# Changelog

## [1.1.0] - 2026-12-23
### Added
- **Local, Indian & World AI Model APIs**: `GET /api/v1/models?region=local|indian|world`, `GET /api/v1/models/regions`, `POST /api/v1/models/route`, and `cinematica models list --region`. Added Indian AI providers (Sarvam AI, Ola Krutrim, AI4Bharat, BharatGen) and expanded World AI providers (Mistral, DeepSeek, Qwen, Black Forest Labs FLUX, ElevenLabs).
- **Web Search & Research Engine**: `research/engine.py` supporting Wikipedia & DuckDuckGo research with deterministic offline dossier fallback (`POST /api/v1/research/search`, `cinematica research search`).
- **100% Offline 3D & Procedural Animation Studio (Zero AI Required)**:
  - Three.js 3D Previz generator (`animation/threejs_engine.py`, `POST /api/v1/offline/threejs`, `cinematica offline threejs`).
  - Procedural 2D motion-graphics MP4 + synthesized audio renderer (`animation/offline_renderer.py`, `POST /api/v1/offline/animate`, `cinematica offline animate`).
- **YouTube & Multi-Platform Release Connectors**: `release/platforms.py` supporting YouTube Data API v3, Vimeo, Instagram Reels, TikTok, OTT/Streaming, and FilmFreeway with strict QC and human-approval gating (`GET /api/v1/release/platforms`, `POST /api/v1/release/prepare`).
- **Full-Stack Web UI & Screenshots**: Verified Vite/TypeScript/Tailwind build, full-stack dashboard, and added `docs/UPGRADE_PLAN.md`.

## [1.0.0] - 2026-12-23
### Added
- Complete 11-stage filmmaking pipeline from Ideation to Release.
- 100 specialized filmmaking agents across 10 departments with schemas, workflows, permissions, and evaluation criteria.
- 500 versioned filmmaking skills across 20 categories (25 skills each) with progressive discovery and executable implementations.
- Core engines: Story/Screenplay (Fountain & FDX), Living Film Universe, Director & Cinematography, Storyboard & Previz, Production Management (INR default + international currencies), Casting & Consent, Art & Design, Capture & Media (FFmpeg + SHA-256), VFX & Animation, Editing (OpenTimelineIO), Sound & Music (EBU R128 loudness), Colour & Mastering (ACES/OCIO metadata), Legal & Rights, Finance, Marketing, Distribution, QC (FFprobe validation), and Release.
- CLI (`cinematica`), FastAPI REST API (`/api/v1/*`), and React + TypeScript + Tailwind CSS dashboard.
- Automated secret scanning, sandboxed execution, audit logging, and human approval gates.
