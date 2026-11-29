from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from ghclient.engine import Engine
from ghclient.server import create_app

H = {"X-GHC": "1"}


@pytest.fixture
def client(config):
    assistant = SimpleNamespace(status=lambda: {"signed_in": False}, send=lambda t: "")
    core = SimpleNamespace(
        config=config,
        assistant=assistant,
        cast=SimpleNamespace(devices=lambda: []),
        homeassistant=SimpleNamespace(configured=False),
    )
    core.engine = Engine(config, assistant, core.cast, core.homeassistant)
    return TestClient(create_app(core), base_url="http://127.0.0.1")


def test_security_guard(client):
    assert client.get("/api/state", headers={"Host": "evil.example"}).status_code == 403
    assert client.post("/api/rules", json={}).status_code == 403  # missing X-GHC


def test_index_is_versioned_and_not_cached(client):
    res = client.get("/")
    assert res.status_code == 200
    assert "__V__" not in res.text and "__NAME__" not in res.text
    assert res.headers["cache-control"] == "no-cache"


def test_rules_crud_and_backup_roundtrip(client):
    created = client.post("/api/rules", headers=H, json={
        "name": "Shutdown", "triggers": [{"type": "pc_power_off"}, {"type": "pc_sleep"}],
        "actions": [{"type": "assistant", "command": "turn off the office lights"}]}).json()
    assert created["id"].startswith("r-")

    assert created["triggers"] == [{"type": "pc_power_off"}, {"type": "pc_sleep"}]
    bad = client.post("/api/rules", headers=H, json={"triggers": [{"type": "pc_power_off"}], "actions": []})
    assert bad.status_code == 400

    backup = client.get("/api/backup")
    assert "attachment" in backup.headers["content-disposition"]
    data = backup.json()

    client.delete(f"/api/rules/{created['id']}", headers=H)
    assert client.get("/api/rules").json() == []

    res = client.post("/api/backup", headers=H, json={"backup": data, "mode": "merge"})
    assert res.json() == {"automations": 1, "quick_commands": len(data["quick_commands"])}
    assert client.get("/api/rules").json()[0]["name"] == "Shutdown"

    assert client.post("/api/backup", headers=H, json={"backup": {"x": 1}}).status_code == 400
