import time

from ghclient.engine import Engine, normalize_app


class FakeAssistant:
    def __init__(self):
        self.sent = []

    def send(self, text):
        self.sent.append(text)
        return ""


def make_engine(config, rules):
    config.set("rules", rules)
    return Engine(config, FakeAssistant(), cast=None, homeassistant=None)


def rule(trigger, *commands, **extra):
    triggers = trigger if isinstance(trigger, list) else [trigger]
    return {"id": extra.pop("id", "r-1"), "name": "t", "enabled": True, "triggers": triggers,
            "actions": [{"type": "assistant", "command": c} for c in commands], **extra}


def test_normalize_app():
    assert normalize_app("Spotify") == "spotify.exe"
    assert normalize_app(r'"C:\Program Files\VLC\vlc.exe"') == "vlc.exe"
    assert normalize_app("") == ""


def test_placeholders_and_json_braces(config):
    engine = make_engine(config, [])
    assert engine.run_action({"type": "assistant", "command": 'say {app} {"x": 1} {unknown}'},
                             {"type": "app_open", "app": "vlc.exe"})
    assert engine.assistant.sent == ['say vlc.exe {"x": 1} {unknown}']


def test_app_event_runs_matching_rule_only(config):
    engine = make_engine(config, [
        rule({"type": "app_open", "app": "vlc.exe"}, "movie lights", id="a"),
        rule({"type": "app_open", "app": "steam.exe"}, "game lights", id="b"),
    ])
    engine.handle_event({"type": "app_open", "app": "VLC.exe"}, blocking=True)
    assert engine.assistant.sent == ["movie lights"]


def test_any_of_multiple_triggers_fires(config):
    engine = make_engine(config, [rule(
        [{"type": "pc_power_on"}, {"type": "app_open", "app": "vlc.exe"}, {"type": "app_close", "app": "steam.exe"}],
        "{event}")])
    engine.handle_event({"type": "app_open", "app": "steam.exe"}, blocking=True)  # not a trigger
    engine.handle_event({"type": "pc_power_on"}, blocking=True)
    engine.handle_event({"type": "app_open", "app": "vlc.exe"}, blocking=True)
    engine.handle_event({"type": "app_close", "app": "steam.exe"}, blocking=True)
    assert engine.assistant.sent == ["PC powered on", "App opened", "App closed"]
    assert engine.watched_apps() == {"vlc.exe", "steam.exe"}


def test_steps_stop_at_first_failure(config):
    engine = make_engine(config, [{
        "id": "r", "name": "t", "enabled": True, "triggers": [{"type": "pc_sleep"}],
        "actions": [{"type": "assistant", "command": "one"}, {"type": "nope"},
                    {"type": "assistant", "command": "never"}],
    }])
    engine.handle_event({"type": "pc_sleep"}, blocking=True)
    assert engine.assistant.sent == ["one"]


def test_cooldown_and_pause(config):
    engine = make_engine(config, [rule({"type": "pc_resume"}, "hi", cooldown_sec=60)])
    engine.handle_event({"type": "pc_resume"}, blocking=True)
    engine.handle_event({"type": "pc_resume"}, blocking=True)
    assert engine.assistant.sent == ["hi"]

    config.set("automations_paused", True)
    engine._last_fired.clear()
    engine.handle_event({"type": "pc_resume"}, blocking=True)
    assert engine.assistant.sent == ["hi"]


def test_disabled_rule_ignored(config):
    engine = make_engine(config, [rule({"type": "pc_sleep"}, "x", enabled=False)])
    engine.handle_event({"type": "pc_sleep"}, blocking=True)
    time.sleep(0.05)
    assert engine.assistant.sent == []
