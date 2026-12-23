"""Scaffolding verification tests for TASK-SETUP-01."""

from pathlib import Path

import yaml
from fastapi.testclient import TestClient

from techassist import __version__
from techassist.api import create_app
from techassist.config import Settings

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_package_version() -> None:
    assert __version__ == "0.1.0"


def test_settings_defaults_and_redaction(monkeypatch) -> None:
    for var in (
        "TECHASSIST_ENV",
        "TECHASSIST_LOG_LEVEL",
        "QDRANT_URL",
        "QDRANT_COLLECTION_PREFIX",
        "HF_TOKEN",
        "FREELLMAPI_BASE_URL",
        "FREELLMAPI_API_KEY",
        "OLLAMA_HOST",
    ):
        monkeypatch.delenv(var, raising=False)

    defaults = Settings(_env_file=None)
    assert defaults.techassist_env == "development"
    assert defaults.techassist_log_level == "INFO"
    assert defaults.qdrant_url == "http://localhost:6333"
    assert defaults.qdrant_collection_prefix == "techassist"
    assert defaults.hf_token is None
    assert defaults.freellmapi_base_url is None
    assert defaults.freellmapi_api_key is None
    assert defaults.ollama_host == "http://localhost:11434"
    assert defaults.redacted_dict()["hf_token"] is None
    assert defaults.redacted_dict()["freellmapi_api_key"] is None

    monkeypatch.setenv("TECHASSIST_ENV", "testing")
    monkeypatch.setenv("HF_TOKEN", "hf_super_secret_token")
    monkeypatch.setenv("FREELLMAPI_API_KEY", "fl_super_secret_key")

    overridden = Settings(_env_file=None)
    assert overridden.techassist_env == "testing"
    assert overridden.hf_token is not None
    assert overridden.hf_token.get_secret_value() == "hf_super_secret_token"
    assert overridden.freellmapi_api_key is not None
    assert overridden.freellmapi_api_key.get_secret_value() == "fl_super_secret_key"

    redacted = overridden.redacted_dict()
    assert redacted["hf_token"] == "***REDACTED***"
    assert redacted["freellmapi_api_key"] == "***REDACTED***"
    assert "hf_super_secret_token" not in str(redacted)
    assert "fl_super_secret_key" not in str(redacted)


def test_health_endpoint() -> None:
    app = create_app(Settings(_env_file=None))
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    payload = response.json()
    assert payload == {
        "status": "ok",
        "service": "techassist",
        "version": "0.1.0",
        "env": "development",
    }
    assert "hf_token" not in payload
    assert "freellmapi_api_key" not in payload


def test_docker_compose_defines_qdrant() -> None:
    compose = yaml.safe_load((REPO_ROOT / "docker-compose.yml").read_text(encoding="utf-8"))
    assert "services" in compose
    assert "qdrant" in compose["services"]
    assert "6333:6333" in compose["services"]["qdrant"]["ports"]


def test_ci_workflow_checks_lock_and_pytest() -> None:
    workflow = yaml.safe_load(
        (REPO_ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    )
    steps = workflow["jobs"]["verify"]["steps"]
    runs = [step.get("run", "") for step in steps if "run" in step]
    assert any("uv lock --check" in cmd for cmd in runs)
    assert any("pytest" in cmd for cmd in runs)


def test_gitignore_and_env_example() -> None:
    gitignore_lines = {
        line.strip()
        for line in (REPO_ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.strip().startswith("#")
    }
    assert ".env" in gitignore_lines
    assert "*.pdf" in gitignore_lines

    env_example = {}
    for line in (REPO_ROOT / ".env.example").read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.strip().startswith("#"):
            key, val = line.split("=", 1)
            env_example[key.strip()] = val.strip()
    assert env_example.get("HF_TOKEN") == ""
    assert env_example.get("FREELLMAPI_API_KEY") == ""
