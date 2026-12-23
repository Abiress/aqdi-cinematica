# AQDI CINEMATICA — Post-v1.1 Upgrade Plan (Agents, Skills & Full Platform)

This roadmap outlines the engineering upgrades planned after v1.1.0 to evolve AQDI CINEMATICA from a verified single-node production platform into a distributed, studio-grade AI & offline filmmaking ecosystem.

---

## 1. Agent Upgrades (`agents/`)
1. **Multi-Agent Crew Orchestration & Handoff Bus**:
   - Add an event-driven inter-agent message bus so `Idea Architect (agent_001)` -> `Head Screenwriter (agent_011)` -> `Cinematographer (agent_034)` -> `Production Manager (agent_043)` -> `Film Editor (agent_078)` can execute chained pipelines with human-in-the-loop checkpoints between stages.
2. **Live Tool-Calling & Structured Output Loops**:
   - Connect `AgentRuntime` to live Local (Ollama/vLLM), Indian (Sarvam/Krutrim), and World (OpenAI/Gemini/Claude) tool-calling APIs with schema validation and automatic retry/fallback.
3. **Universe-Grounded Memory (RAG)**:
   - Index the Living Film Universe entities, timelines, and approved script versions so every creative agent queries canonical facts before generating new scenes.
4. **Per-Agent Evaluation Harness**:
   - Build automated scoring benchmarks (`benchmarks/`) measuring Fountain syntax validity, continuity catch rate, shot-coverage completeness, and budget accuracy.

---

## 2. Skill Upgrades (`skills/`)
1. **Deep Domain Implementations Across All 20 Categories**:
   - Upgrade remaining template-dispatched `scripts/run.py` modules with specialized computational implementations (e.g., hyperfocal DoF & FOV calculators, 180-degree eyeline validators, ACES LUT generators, SRT/VTT timecode shifters, tax-incentive calculators).
2. **Dependency DAG & Compatibility Resolver**:
   - Enforce `dependencies` topological ordering and version-range checks during `cinematica skills install`.
3. **Signed Third-Party Skill Marketplace**:
   - Add SHA-256 manifest verification and sandboxed subprocess resource limits (`ulimit` / memory / timeout) for community-contributed skills.

---

## 3. Full Project & Infrastructure Upgrades
1. **Interactive Three.js Viewport in Web UI (`interfaces/web/`)**:
   - Embed a live `three` WebGL canvas directly inside the `Previsualization` workspace tab with timeline scrubber, camera rig toggles, and actor drag-and-drop blocking.
2. **Distributed Task Queue (PostgreSQL + Redis/Celery)**:
   - Offload heavy FFmpeg transcodes, proxy generation, and 3D renders to background workers with live WebSocket progress streaming in the dashboard.
3. **Blender (`bpy`) & ComfyUI Headless Runners**:
   - Add headless Blender Python scripts for 3D previz/EXR passes and a ComfyUI API workflow runner for storyboard/concept art generation.
4. **OAuth2 Live Publishing Flows**:
   - Implement full OAuth2 device/callback flows for YouTube Data API v3, Vimeo, and FilmFreeway while preserving mandatory QC + human approval gates.
5. **CI/CD & Container Releases**:
   - Add GitHub Actions workflows for automated `pytest`, `tsc && vite build`, `cinematica security audit`, and Docker image builds.
