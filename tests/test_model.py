import json

import pytest

from ghclient import model
from ghclient.config import Config

RULE = {
    "name": "Steam lights",
    "triggers": [{"type": "app_open", "app": "Steam"}],
    "actions": [{"type": "assistant", "command": "dim the lights"}, {"type": "wait", "seconds": 2}],
}


def test_validate_rule_normalizes_app_and_defaults():
    rule = model.validate_rule(RULE)
    assert rule["triggers"] == [{"type": "app_open", "app": "steam.exe"}]
    assert rule["enabled"] is True and rule["delay_sec"] == 0.0
    assert rule["id"].startswith("r-")


@pytest.mark.parametrize("bad, msg", [
    ({**RULE, "triggers": [{"type": "nope"}]}, "Unknown trigger"),
    ({**RULE, "triggers": [{"type": "app_close"}]}, "Choose which app"),
    ({**RULE, "triggers": []}, "at least one trigger"),
    ({**RULE, "actions": []}, "at least one step"),
    ({**RULE, "actions": [{"type": "routine"}]}, "Unknown action type"),
    ({**RULE, "delay_sec": "soon"}, "numbers"),
    ("not a dict", "must be an object"),
])
def test_validate_rule_rejects(bad, msg):
    with pytest.raises(ValueError, match=msg):
        model.validate_rule(bad)


def test_multiple_triggers_deduped_in_order():
    rule = model.validate_rule({**RULE, "triggers": [
        {"type": "pc_power_on"}, {"type": "app_open", "app": "VLC"}, {"type": "app_open", "app": "vlc.exe"},
        {"type": "pc_resume"}, {"type": "pc_power_on"}]})
    assert rule["triggers"] == [{"type": "pc_power_on"}, {"type": "app_open", "app": "vlc.exe"}, {"type": "pc_resume"}]


def test_legacy_single_trigger_accepted():
    legacy = {k: v for k, v in RULE.items() if k != "triggers"} | {"trigger": {"type": "pc_sleep"}}
    assert model.validate_rule(legacy)["triggers"] == [{"type": "pc_sleep"}]


def test_clean_quick_commands_drops_incomplete():
    out = model.clean_quick_commands([{"label": "On", "command": "lights on"}, {"label": "", "command": "x"}, 5])
    assert len(out) == 1 and out[0]["icon"] == "spark"


def test_backup_excludes_secrets(config: Config):
    config.set("homeassistant", {"url": "http://ha:8123", "token": "SECRET"})
    data = json.dumps(model.build_backup(config))
    assert "SECRET" not in data
    assert "http://ha:8123" in data


def test_backup_roundtrip_merge_and_replace(config: Config, tmp_path):
    config.set("rules", [model.validate_rule(RULE, "r-1")])
    backup = json.loads(json.dumps(model.build_backup(config)))

    other = Config(tmp_path / "other.json")
    other.set("rules", [model.validate_rule({**RULE, "name": "Mine"}, "r-2")])

    model.apply_backup(other, backup, "merge")
    assert [r["id"] for r in other.get("rules")] == ["r-2", "r-1"]

    # merging again updates in place rather than duplicating
    model.apply_backup(other, backup, "merge")
    assert len(other.get("rules")) == 2

    backup["settings"]["process_poll_interval"] = 5
    model.apply_backup(other, backup, "replace")
    assert [r["id"] for r in other.get("rules")] == ["r-1"]
    assert other.get("process_poll_interval") == 5


def test_bad_backup_changes_nothing(config: Config):
    config.set("rules", [model.validate_rule(RULE, "r-1")])
    backup = model.build_backup(config)
    backup["automations"].append({"name": "broken", "triggers": [{"type": "x"}], "actions": []})
    with pytest.raises(ValueError, match="Automation #2"):
        model.apply_backup(config, backup, "replace")
    assert [r["id"] for r in config.get("rules")] == ["r-1"]


def test_rejects_foreign_or_newer_files(config: Config):
    with pytest.raises(ValueError, match="not a backup"):
        model.apply_backup(config, {"rules": []})
    newer = {**model.build_backup(config), "version": model.BACKUP_VERSION + 1}
    with pytest.raises(ValueError, match="newer version"):
        model.apply_backup(config, newer)


def test_config_migration_drops_removed_routines(tmp_path):
    path = tmp_path / "config.json"
    path.write_text(json.dumps({
        "routines": [{"id": "rt-1", "name": "Bed"}],
        "rules": [
            {"id": "r-1", "name": "x", "trigger": {"type": "pc_sleep"}, "enabled": True,
             "actions": [{"type": "routine", "routine_id": "rt-1"}]},
            {"id": "r-2", "name": "y", "trigger": {"type": "app_open", "app": "vlc.exe"}, "enabled": True,
             "actions": [{"type": "wait", "seconds": 1}]},
        ],
        "quick_commands": [{"id": "q", "label": "x", "command": "y", "kind": "routine"}],
    }))
    cfg = Config(path)
    assert cfg.get("routines") is None
    rule, other = cfg.get("rules")
    assert rule["actions"] == [] and rule["enabled"] is False
    assert other["triggers"] == [{"type": "app_open", "app": "vlc.exe"}] and "trigger" not in other
    assert "kind" not in cfg.get("quick_commands")[0]
