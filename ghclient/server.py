"""Local REST API + static web UI. Bound to 127.0.0.1 only."""

from __future__ import annotations

import asyncio
from datetime import datetime
import json
import queue
from pathlib import Path
from typing import TYPE_CHECKING, Any

from fastapi import Body, FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

from . import DISPLAY_NAME, __version__, autostart
from .activity import activity
from . import model
from .config import DATA_DIR
from .engine import APP_EVENTS, EVENT_TYPES, normalize_app
from .watchers.processes import running_apps

if TYPE_CHECKING:
    from .app import App

WEB_DIR = Path(__file__).parent / "web"
ALLOWED_HOSTS = {"127.0.0.1", "localhost"}


def create_app(core: "App") -> FastAPI:
    api = FastAPI(title=DISPLAY_NAME, docs_url=None, redoc_url=None, openapi_url=None)
    cfg = core.config

    @api.middleware("http")
    async def guard(request: Request, call_next):
        # Block DNS-rebinding (foreign Host header) and cross-site form posts (custom header
        # forces a CORS preflight, which we never approve).
        host = (request.headers.get("host") or "").rsplit(":", 1)[0].strip("[]")
        if host not in ALLOWED_HOSTS:
            return JSONResponse({"detail": "Forbidden host"}, status_code=403)
        if request.method not in ("GET", "HEAD") and request.headers.get("x-ghc") != "1":
            return JSONResponse({"detail": "Missing X-GHC header"}, status_code=403)
        response = await call_next(request)
        # Always revalidate UI files and API data, so an app update is picked up immediately.
        response.headers.setdefault("Cache-Control", "no-cache")
        return response

    def fail(exc: Exception, status: int = 400):
        raise HTTPException(status_code=status, detail=str(exc)) from exc

    # ----- general ---------------------------------------------------------
    @api.get("/api/state")
    def state() -> dict[str, Any]:
        return {
            "version": __version__,
            "name": DISPLAY_NAME,
            "data_dir": str(DATA_DIR),
            "event_types": EVENT_TYPES,
            "assistant": core.assistant.status(),
            "homeassistant": {"configured": core.homeassistant.configured,
                              "url": cfg.get("homeassistant", {}).get("url", "")},
            "cast": {"enabled": cfg.get("cast", {}).get("enabled", True),
                     "known_hosts": cfg.get("cast", {}).get("known_hosts", [])},
            "settings": {
                "automations_paused": cfg.get("automations_paused", False),
                "process_poll_interval": cfg.get("process_poll_interval", 2.0),
                "start_with_windows": autostart.is_enabled(),
            },
        }

    @api.put("/api/settings")
    def update_settings(body: dict = Body(...)) -> dict:
        if "automations_paused" in body:
            cfg.set("automations_paused", bool(body["automations_paused"]))
            activity.add("system", "Automations paused" if body["automations_paused"] else "Automations resumed")
        if "process_poll_interval" in body:
            cfg.set("process_poll_interval", max(0.5, min(30.0, float(body["process_poll_interval"]))))
        if "start_with_windows" in body:
            try:
                autostart.set_enabled(bool(body["start_with_windows"]))
            except OSError as exc:
                fail(exc, 409)
        return state()["settings"]

    @api.get("/api/processes")
    def processes() -> list[dict[str, str]]:
        return running_apps()

    # ----- activity --------------------------------------------------------
    @api.get("/api/activity")
    def get_activity(limit: int = 200) -> list[dict]:
        return activity.recent(limit)

    @api.get("/api/activity/stream")
    async def stream(request: Request):
        q = activity.subscribe()

        async def gen():
            try:
                yield "retry: 3000\n\n"
                idle = 0.0
                while not await request.is_disconnected():
                    try:
                        item = q.get_nowait()
                    except queue.Empty:
                        await asyncio.sleep(0.4)
                        idle += 0.4
                        if idle >= 15:
                            idle = 0.0
                            yield ": keepalive\n\n"
                        continue
                    idle = 0.0
                    yield f"data: {json.dumps(item, default=str)}\n\n"
            finally:
                activity.unsubscribe(q)

        return StreamingResponse(gen(), media_type="text/event-stream",
                                 headers={"Cache-Control": "no-cache"})

    # ----- Google Assistant -------------------------------------------------
    @api.post("/api/assistant/command")
    def assistant_command(body: dict = Body(...)) -> dict:
        command = str(body.get("command", "")).strip()
        try:
            reply = core.assistant.send(command)
        except Exception as exc:
            activity.add("action", f'Assistant: "{command}" failed: {exc}', "error")
            fail(exc)
        activity.add("action", f'Assistant: "{command}"', "success", reply=reply or "(no reply)")
        return {"reply": reply}

    @api.post("/api/assistant/client-secret")
    def assistant_secret(body: dict = Body(...)) -> dict:
        try:
            core.assistant.save_client_secret(str(body.get("content", "")))
        except Exception as exc:
            fail(exc)
        return core.assistant.status()

    @api.post("/api/assistant/signin")
    def assistant_signin() -> dict:
        try:
            core.assistant.start_sign_in()
        except Exception as exc:
            fail(exc)
        return core.assistant.status()

    @api.post("/api/assistant/signout")
    def assistant_signout() -> dict:
        core.assistant.sign_out()
        return core.assistant.status()

    @api.put("/api/assistant/settings")
    def assistant_settings(body: dict = Body(...)) -> dict:
        language = str(body.get("language") or "en-US").strip()
        cfg.set("assistant", {**cfg.get("assistant", {}), "language": language})
        return core.assistant.status()

    # ----- quick commands ---------------------------------------------------
    @api.get("/api/quick-commands")
    def get_quick() -> list[dict]:
        return cfg.get("quick_commands", [])

    @api.put("/api/quick-commands")
    def put_quick(items: list[dict] = Body(...)) -> list[dict]:
        try:
            clean = model.clean_quick_commands(items)
        except ValueError as exc:
            fail(exc)
        cfg.set("quick_commands", clean)
        return clean

    # ----- Cast speakers ---------------------------------------------------
    @api.get("/api/cast/devices")
    def cast_devices() -> list[dict]:
        return core.cast.devices()

    @api.post("/api/cast/connect")
    def cast_connect() -> list[dict]:
        core.cast.connect_all()
        return core.cast.devices()

    @api.post("/api/cast/rescan")
    def cast_rescan(body: dict = Body(default={})) -> dict:
        cast_cfg = cfg.get("cast", {})
        if "known_hosts" in body:
            cast_cfg["known_hosts"] = [h.strip() for h in body["known_hosts"] if str(h).strip()]
        if "enabled" in body:
            cast_cfg["enabled"] = bool(body["enabled"])
        cfg.set("cast", cast_cfg)
        core.cast.stop()
        core.cast.start()
        return {"ok": True}

    @api.post("/api/cast/{device_id}/control")
    def cast_control(device_id: str, body: dict = Body(...)) -> dict:
        try:
            result = core.cast.control(device_id, str(body.get("op", "")), body.get("value"))
        except Exception as exc:
            fail(exc)
        return {"result": result}

    # ----- Home Assistant ---------------------------------------------------
    @api.put("/api/ha/settings")
    def ha_settings(body: dict = Body(...)) -> dict:
        ha = cfg.get("homeassistant", {})
        ha["url"] = str(body.get("url", ha.get("url", ""))).strip()
        if body.get("token"):  # empty = keep existing token
            ha["token"] = str(body["token"]).strip()
        if body.get("clear"):
            ha = {"url": "", "token": ""}
        cfg.set("homeassistant", ha)
        return {"configured": core.homeassistant.configured, "url": ha["url"]}

    @api.post("/api/ha/test")
    def ha_test() -> dict:
        try:
            return {"message": core.homeassistant.test()}
        except Exception as exc:
            fail(exc)

    @api.get("/api/ha/entities")
    def ha_entities() -> list[dict]:
        if not core.homeassistant.configured:
            return []
        try:
            return core.homeassistant.entities()
        except Exception as exc:
            fail(exc, 502)

    @api.post("/api/ha/toggle")
    def ha_toggle(body: dict = Body(...)) -> dict:
        try:
            core.homeassistant.toggle(str(body.get("entity_id", "")))
        except Exception as exc:
            fail(exc)
        return {"ok": True}

    # ----- rules -----------------------------------------------------------
    def validate_rule(raw: dict, rule_id: str | None = None) -> dict:
        try:
            return model.validate_rule(raw, rule_id)
        except ValueError as exc:
            raise HTTPException(400, str(exc)) from exc

    @api.get("/api/rules")
    def get_rules() -> list[dict]:
        return cfg.get("rules", [])

    @api.post("/api/rules")
    def create_rule(body: dict = Body(...)) -> dict:
        rule = validate_rule(body, model.new_id("r-"))
        cfg.set("rules", cfg.get("rules", []) + [rule])
        return rule

    @api.put("/api/rules/{rule_id}")
    def update_rule(rule_id: str, body: dict = Body(...)) -> dict:
        rules = cfg.get("rules", [])
        for i, existing in enumerate(rules):
            if existing["id"] == rule_id:
                rules[i] = validate_rule({**existing, **body}, rule_id)
                cfg.set("rules", rules)
                return rules[i]
        raise HTTPException(404, "Rule not found")

    @api.delete("/api/rules/{rule_id}")
    def delete_rule(rule_id: str) -> dict:
        cfg.set("rules", [r for r in cfg.get("rules", []) if r["id"] != rule_id])
        return {"ok": True}

    @api.post("/api/rules/{rule_id}/run")
    def run_rule(rule_id: str) -> dict:
        for rule in cfg.get("rules", []):
            if rule["id"] == rule_id:
                first = (rule.get("triggers") or [{"type": "manual"}])[0]
                event = {"type": first["type"], "app": first.get("app", "")}
                core.engine.run_rule(rule, event, honor_delay=False)
                return {"ok": True}
        raise HTTPException(404, "Rule not found")

    @api.post("/api/events/simulate")
    def simulate(body: dict = Body(...)) -> dict:
        etype = body.get("type")
        if etype not in EVENT_TYPES:
            raise HTTPException(400, "Unknown event type")
        event = {"type": etype, "simulated": True}
        if etype in APP_EVENTS:
            event["app"] = normalize_app(body.get("app", ""))
        core.engine.handle_event(event)
        return {"ok": True}

    @api.post("/api/actions/test")
    def test_action(body: dict = Body(...)) -> dict:
        ok = core.engine.run_action(body, {"type": "manual"})
        if not ok:
            last = next((a for a in reversed(activity.recent(5)) if a["level"] == "error"), None)
            raise HTTPException(400, last["message"] if last else "Action failed")
        return {"ok": True}

    # ----- backup / restore ---------------------------------------------------
    @api.get("/api/backup")
    def export_backup():
        stamp = datetime.now().strftime("%Y-%m-%d")
        return JSONResponse(model.build_backup(cfg), headers={
            "Content-Disposition": f'attachment; filename="google-home-client-backup-{stamp}.json"'})

    @api.post("/api/backup")
    def import_backup(body: dict = Body(...)) -> dict:
        try:
            counts = model.apply_backup(cfg, body.get("backup"), str(body.get("mode") or "merge"))
        except ValueError as exc:
            fail(exc)
        activity.add("system", "Backup imported", "success", mode=body.get("mode") or "merge", **counts)
        return counts

    # ----- UI --------------------------------------------------------------
    api.mount("/static", StaticFiles(directory=WEB_DIR), name="static")

    @api.get("/")
    def index():
        # Version-stamp asset URLs so an updated app never runs with stale cached JS/CSS.
        page = (WEB_DIR / "index.html").read_text(encoding="utf-8").replace("__V__", __version__).replace("__NAME__", DISPLAY_NAME)
        return HTMLResponse(page, headers={"Cache-Control": "no-cache"})

    return api
