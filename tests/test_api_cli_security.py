"""Tests for FastAPI REST API, Typer CLI, Sandbox Security, and Secret Scanning."""

from pathlib import Path
from fastapi.testclient import TestClient
import pytest
from typer.testing import CliRunner

from core.security import scan_directory_for_secrets, validate_sandbox_path
from interfaces.api.app import app
from interfaces.cli.main import app as cli_app


def test_api_endpoints():
    client = TestClient(app)
    r = client.get("/api/v1/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"

    assert len(client.get("/api/v1/agents").json()) == 100
    assert len(client.get("/api/v1/skills").json()) == 500
    assert client.get("/api/v1/system/status").json()["agents_registered"] == 100

    idea = client.post("/api/v1/story/ideas", json={"title": "Echoes", "premise": "A sound engineer hears the past."})
    assert idea.status_code == 200
    assert "logline" in idea.json()

    # Local, Indian, and World model APIs
    regions = client.get("/api/v1/models/regions")
    assert regions.status_code == 200
    counts = regions.json()["counts"]
    assert counts["local"] >= 5
    assert counts["indian"] >= 4
    assert counts["world"] >= 8

    indian_models = client.get("/api/v1/models?region=indian").json()
    assert any(m["id"] == "sarvam" for m in indian_models)

    routed = client.post("/api/v1/models/route", json={"model_class": "language", "region": "indian", "language": "hi"})
    assert routed.status_code == 200
    assert routed.json()["available"] is True


def test_cli_commands():
    runner = CliRunner()
    res = runner.invoke(cli_app, ["doctor"])
    assert res.exit_code == 0
    assert "100" in res.stdout
    assert "500" in res.stdout

    sec = runner.invoke(cli_app, ["security", "audit"])
    assert sec.exit_code == 0


def test_sandbox_and_secret_scanner(tmp_path):
    with pytest.raises(PermissionError):
        validate_sandbox_path(tmp_path / ".." / "outside.txt", tmp_path)

    bad_file = tmp_path / "leak.py"
    bad_file.write_text('API_KEY = "sk-' + 'A1B2C3D4E5F6G7H8I9J0K1L2"\n', encoding="utf-8")
    findings = scan_directory_for_secrets(tmp_path)
    assert len(findings) == 1
    assert findings[0]["type"] == "secret_pattern"

    # Verify the actual repository has 0 secrets
    repo_findings = scan_directory_for_secrets(Path("."))
    assert repo_findings == [], f"Unexpected secret findings: {repo_findings}"
