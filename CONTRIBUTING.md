# Contributing to AQDI CINEMATICA

Thank you for contributing to **AQDI CINEMATICA**!

## Development Setup
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

## Contributing Agents & Skills
- **Agents**: All 100 specialist agents are defined in `agents/` with explicit input/output schemas, required skills, permissions, and evaluation criteria.
- **Skills**: All 500 skills live under `skills/<category>/<skill-slug>/` and must include `SKILL.md`, `README.md`, `schemas/`, `scripts/`, `references/`, `tests/`, and `examples/`.

## Security & Privacy Rules
- Never commit `.env` files, API keys, private screenplays, unreleased footage, or downloaded model weights.
- Run `cinematica security audit` before opening a pull request.
