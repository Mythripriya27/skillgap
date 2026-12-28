from __future__ import annotations

import json
from pathlib import Path

from fastapi.testclient import TestClient

from skillgap.api import app

client = TestClient(app)


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_analyze_success_with_aliases_and_prereqs() -> None:
    response = client.post(
        "/analyze",
        json={"role": "backend_junior", "skills": ["py", "postgres", "containers", "rust"]},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["role"] == "backend_junior"
    assert data["matched"] == ["docker", "python", "sql"]
    assert data["missing"] == ["fastapi", "git"]
    assert data["learning_order"] == ["git", "fastapi"]
    assert data["unknown"] == ["rust"]


def test_analyze_unknown_role_returns_404() -> None:
    response = client.post(
        "/analyze",
        json={"role": "staff_ml_wizard", "skills": ["python"]},
    )
    assert response.status_code == 404
    assert "Unknown role" in response.json()["detail"]


def test_analyze_cycle_returns_422(tmp_path: Path, monkeypatch) -> None:
    cyclic_catalog = {
        "skills": {
            "a": {"name": "A", "aliases": [], "prereqs": ["b"]},
            "b": {"name": "B", "aliases": [], "prereqs": ["a"]},
        },
        "roles": {
            "demo": ["a", "b"],
        },
    }
    catalog_file = tmp_path / "cyclic.json"
    catalog_file.write_text(json.dumps(cyclic_catalog), encoding="utf-8")
    monkeypatch.setenv("SKILLGAP_CATALOG_PATH", str(catalog_file))

    response = client.post(
        "/analyze",
        json={"role": "demo", "skills": []},
    )
    assert response.status_code == 422
    assert "cycle" in response.json()["detail"].lower()