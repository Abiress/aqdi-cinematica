# AQDI CINEMATICA Architecture

## Modular Production Engines
- `core/`: Settings, SQLAlchemy persistence (SQLite/PostgreSQL), project lifecycle, provenance, security & human approval gates.
- `agents/`: 100 specialized agents across 10 departments + multi-agent runtime.
- `skills/`: 500 versioned skills across 20 categories with progressive discovery (`index.json` -> `SKILL.md` -> `scripts/run.py`).
- `providers/`: Model-independent local & online AI routing with deterministic offline fallback.
- `creative/`, `story/`, `universe/`: Concept development, Fountain/FDX screenplays, and Living Film Universe continuity graph.
- `directing/`, `storyboard/`, `production/`, `casting/`, `design/`: Shot lists, PNG storyboard previz, INR/multi-currency scheduling, consent tracking, art manifests.
- `media/`, `vfx/`, `animation/`, `editing/`, `audio/`, `colour/`: FFmpeg/FFprobe ingestion & SHA-256 verification, OpenTimelineIO timelines, EBU R128 loudness, ACES/OCIO metadata.
- `legal/`, `finance/`, `marketing/`, `distribution/`, `quality/`, `release/`: Rights checklists, estimate/actual separation, EPK/trailer plans, FFprobe QC, human-gated release.
- `interfaces/`: Typer CLI (`cinematica`), FastAPI REST API (`/api/v1/*`), and React + TypeScript + Tailwind CSS dashboard.
