# Third-Party Licenses & Software Integrations

AQDI CINEMATICA original source code is licensed under the **Apache License 2.0**.

## Python Dependencies (verified in `pyproject.toml`)
- **FastAPI** — MIT License
- **Pydantic / pydantic-settings** — MIT License
- **SQLAlchemy** — MIT License
- **Typer / Rich** — MIT License
- **HTTPX** — BSD-3-Clause License
- **PyYAML** — MIT License
- **Pillow** — HPND / MIT-CMU License
- **OpenTimelineIO** — Apache License 2.0
- **NumPy** — BSD-3-Clause License
- **Pytest** — MIT License

## External Production Tools (Orchestrated via Supported CLI/Formats)
- **FFmpeg** — LGPL 2.1+ / GPL (system binary, invoked via subprocess)
- **Blender** — GPL v3+ (external software adapter, not bundled)
- **Kdenlive** — GPL v3+ (timeline interchange via OTIO/MLT)
- **DaVinci Resolve** — Proprietary (supported interchange formats only: OTIO, EDL, XML)
- **Natron** — MPL 2.0 (external node compositing adapter)
- **Audacity** — GPL v2+ (external audio workflow adapter)
- **OpenColorIO / OpenEXR / OpenImageIO** — BSD-3-Clause License

## AI Models & Providers
Model weights are NOT bundled. Users must verify each model's license, weights, and commercial rights before enabling it.
