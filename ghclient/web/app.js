"use strict";

/* ================= helpers ================= */
const $ = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];
const SVGNS = "http://www.w3.org/2000/svg";

const ICONS = {
  home: '<path d="M3 10.5 12 3l9 7.5"/><path d="M5 9.5V20h14V9.5"/><path d="M10 20v-6h4v6"/>',
  bolt: '<path d="M13 2 4 14h7l-1 8 9-12h-7z"/>',
  pulse: '<path d="M3 12h4l3-8 4 16 3-8h4"/>',
  gear: '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1A1.7 1.7 0 0 0 9 19.4a1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1A1.7 1.7 0 0 0 4.7 15a1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1A1.7 1.7 0 0 0 4.6 9a1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1A1.7 1.7 0 0 0 9 4.7a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1A1.7 1.7 0 0 0 19.4 9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/>',
  send: '<path d="M22 2 11 13"/><path d="M22 2 15 22l-4-9-9-4z"/>',
  edit: '<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z"/>',
  refresh: '<path d="M21 12a9 9 0 1 1-2.6-6.4L21 8"/><path d="M21 3v5h-5"/>',
  plus: '<path d="M12 5v14M5 12h14"/>',
  close: '<path d="M18 6 6 18M6 6l12 12"/>',
  flask: '<path d="M9 3h6M10 3v6L4.5 19A1.5 1.5 0 0 0 6 21h12a1.5 1.5 0 0 0 1.5-2L14 9V3"/><path d="M7 15h10"/>',
  upload: '<path d="M12 16V4M7 9l5-5 5 5"/><path d="M4 16v4h16v-4"/>',
  download: '<path d="M12 4v12M7 11l5 5 5-5"/><path d="M4 16v4h16v-4"/>',
  power: '<path d="M12 2v10"/><path d="M18.4 6.6a9 9 0 1 1-12.8 0"/>',
  app: '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 9h18M10 13.5l2.5 2.5 2.5-2.5"/>',
  app_close: '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 9h18M10 12.5l4 4M14 12.5l-4 4"/>',
  moon: '<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/>',
  sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
  speaker: '<rect x="5" y="2" width="14" height="20" rx="3"/><circle cx="12" cy="14" r="4"/><circle cx="12" cy="6.5" r="1"/>',
  tv: '<rect x="2" y="5" width="20" height="13" rx="2"/><path d="M8 21h8"/>',
  group: '<rect x="2" y="7" width="8" height="14" rx="2"/><rect x="14" y="7" width="8" height="14" rx="2"/><path d="M6 3h12"/>',
  play: '<path d="M7 4v16l13-8z"/>',
  pause: '<path d="M8 4v16M16 4v16"/>',
  stop: '<rect x="6" y="6" width="12" height="12" rx="1.5"/>',
  next: '<path d="M5 4v16l11-8z"/><path d="M19 5v14"/>',
  prev: '<path d="M19 4v16L8 12z"/><path d="M5 5v14"/>',
  vol: '<path d="M11 5 6 9H2v6h4l5 4z"/><path d="M15.5 8.5a5 5 0 0 1 0 7M19 5a10 10 0 0 1 0 14"/>',
  mute: '<path d="M11 5 6 9H2v6h4l5 4z"/><path d="m23 9-6 6M17 9l6 6"/>',
  chat: '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
  bulb: '<path d="M9 18h6M10 22h4"/><path d="M12 2a7 7 0 0 0-4 12.7V17h8v-2.3A7 7 0 0 0 12 2z"/>',
  "bulb-off": '<path d="M9 18h6M10 22h4"/><path d="M12 2a7 7 0 0 0-4 12.7V17h8v-2.3A7 7 0 0 0 12 2z"/><path d="M3 3l18 18"/>',
  spark: '<path d="M12 3v4M12 17v4M3 12h4M17 12h4M5.6 5.6l2.8 2.8M15.6 15.6l2.8 2.8M5.6 18.4l2.8-2.8M15.6 8.4l2.8-2.8"/>',
  list: '<path d="M4 6h10M4 12h10M4 18h6"/><path d="m16 15 5 3-5 3z"/>',
  web: '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>',
  timer: '<circle cx="12" cy="13" r="8"/><path d="M12 9v4l2 2M9 2h6"/>',
  trash: '<path d="M3 6h18M8 6V4h8v2M6 6l1 14h10l1-14"/>',
  check: '<path d="m5 12 5 5L20 7"/>',
  alert: '<circle cx="12" cy="12" r="9"/><path d="M12 8v4M12 16h.01"/>',
  info: '<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/>',
  up: '<path d="M12 19V5M5 12l7-7 7 7"/>',
  down: '<path d="M12 5v14M19 12l-7 7-7-7"/>',
  run: '<path d="M7 4v16l13-8z"/>',
  switch: '<rect x="2" y="7" width="20" height="10" rx="5"/><circle cx="16" cy="12" r="2.5"/>',
  fan: '<circle cx="12" cy="12" r="2"/><path d="M12 10c0-4 1-7 4-7s2 5-2 7M14 12c4 0 7 1 7 4s-5 2-7-2M12 14c0 4-1 7-4 7s-2-5 2-7M10 12c-4 0-7-1-7-4s5-2 7 2"/>',
  lock: '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
  thermo: '<path d="M14 14.8V4a2 2 0 0 0-4 0v10.8a4 4 0 1 0 4 0z"/>',
  blinds: '<path d="M4 3h16M5 3v18M19 3v18M5 8h14M5 13h14M5 18h14"/>',
};

function svgIcon(name) {
  const s = document.createElementNS(SVGNS, "svg");
  s.setAttribute("data-icon", name);
  s.setAttribute("viewBox", "0 0 24 24");
  s.setAttribute("aria-hidden", "true");
  s.innerHTML = ICONS[name] || ICONS.spark;
  return s;
}
function hydrateIcons(root = document) {
  $$("svg[data-icon]", root).forEach((s) => {
    if (!s.childElementCount) {
      s.setAttribute("viewBox", "0 0 24 24");
      s.setAttribute("aria-hidden", "true");
      s.innerHTML = ICONS[s.dataset.icon] || "";
    }
  });
}

/** Tiny element builder. Strings become text nodes (never HTML). */
function h(tag, attrs = {}, ...children) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v === null || v === undefined || v === false) continue;
    if (k === "class") el.className = v;
    else if (k.startsWith("on") && typeof v === "function") el.addEventListener(k.slice(2), v);
    else if (k === "dataset") Object.assign(el.dataset, v);
    else if (k === "value") el.value = v;
    else if (k in el && typeof v !== "string") el[k] = v;
    else el.setAttribute(k, v === true ? "" : v);
  }
  for (const c of children.flat()) {
    if (c === null || c === undefined || c === false) continue;
    el.append(c instanceof Node ? c : document.createTextNode(String(c)));
  }
  return el;
}
const iconBtn = (name, title, onclick, extra = {}) =>
  h("button", { type: "button", class: "icon-btn", title, "aria-label": title, onclick, ...extra }, svgIcon(name));

let quietUntil = 0; // errors caused by a click are shown by that click, not again by the live feed
async function api(method, path, body) {
  if (method !== "GET") quietUntil = Date.now() + 4000;
  const res = await fetch(path, {
    method,
    headers: { "Content-Type": "application/json", "X-GHC": "1" },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(typeof data.detail === "string" ? data.detail : `Request failed (${res.status})`);
  return data;
}

function toast(message, isError = false) {
  const t = h("div", { class: "toast" + (isError ? " error" : ""), role: "status" }, message);
  $("#toasts").append(t);
  setTimeout(() => t.remove(), isError ? 6000 : 3200);
}

async function withBusy(el, fn) {
  el.classList.add("busy");
  if ("disabled" in el) el.disabled = true;
  try { return await fn(); } finally { el.classList.remove("busy"); if ("disabled" in el) el.disabled = false; }
}

/* ================= state & metadata ================= */
const state = {
  info: null,
  rules: [],
  quick: [],
  cast: [],
  ha: [],
  apps: [],
  view: "home",
  unread: 0,
  feedFilter: "all",
  feed: [],
};

const TRIGGERS = {
  pc_power_on: { label: "PC turns on", icon: "power", cls: "t-power_on", hint: "When Windows starts and you sign in" },
  pc_power_off: { label: "PC shuts down", icon: "power", cls: "t-power_off", hint: "Shut down, restart or sign out" },
  app_open: { label: "App opens", icon: "app", cls: "t-app", hint: "A specific program starts" },
  app_close: { label: "App closes", icon: "app_close", cls: "t-app", hint: "A specific program exits" },
  pc_sleep: { label: "PC goes to sleep", icon: "moon", cls: "t-sleep", hint: "Sleep or hibernate" },
  pc_resume: { label: "PC wakes up", icon: "sun", cls: "t-sleep", hint: "Resume from sleep" },
};

const CAST_OPS = {
  volume: "Set volume", volume_up: "Volume up", volume_down: "Volume down", mute: "Mute", unmute: "Unmute",
  play: "Play", pause: "Pause", stop: "Stop / close app", next: "Next track", previous: "Previous track",
  say: "Say a message", play_url: "Play media URL",
};

const ACTIONS = {
  assistant: { label: "Assistant command", icon: "chat", make: () => ({ type: "assistant", command: "" }),
    summary: (a) => `“${a.command}”` },
  cast: { label: "Speaker control", icon: "speaker", make: () => ({ type: "cast", device: "", op: "volume", value: 30 }),
    summary: (a) => `${a.device || "Speaker"}: ${(CAST_OPS[a.op] || a.op).toLowerCase()}${a.op === "volume" ? ` ${a.value}%` : ""}${a.op === "say" ? ` “${a.value}”` : ""}` },
  ha_service: { label: "Home Assistant", icon: "home", make: () => ({ type: "ha_service", service: "light.turn_on", entity_id: "" }),
    summary: (a) => `${a.service}${a.entity_id ? " · " + a.entity_id : ""}` },
  webhook: { label: "Webhook", icon: "web", make: () => ({ type: "webhook", method: "POST", url: "", body: '{"event": "{event}", "app": "{app}"}' }),
    summary: (a) => `${a.method} ${a.url.replace(/^https?:\/\//, "").slice(0, 40)}` },
  wait: { label: "Wait", icon: "timer", make: () => ({ type: "wait", seconds: 5 }), summary: (a) => `Wait ${a.seconds}s` },
};

/* ================= navigation ================= */
function showView(name) {
  if (!$("#view-" + name)) name = "home";
  state.view = name;
  $$(".view").forEach((v) => (v.hidden = v.id !== "view-" + name));
  $$("nav a").forEach((a) => a.classList.toggle("active", a.dataset.view === name));
  if (name === "activity") { state.unread = 0; updateBadge(); }
  if (name === "home") refreshHome();
  if (name === "automations") loadRules();
  if (name === "settings") loadState();
}
window.addEventListener("hashchange", () => showView(location.hash.slice(1)));

/* ================= home ================= */
function setGreeting() {
  const hr = new Date().getHours();
  $("#greeting").textContent = hr < 5 ? "Good night" : hr < 12 ? "Good morning" : hr < 18 ? "Good afternoon" : "Good evening";
}

async function sendCommand(command) {
  const reply = $("#ask-reply");
  try {
    const res = await api("POST", "/api/assistant/command", { command });
    reply.hidden = false;
    reply.className = "reply";
    reply.textContent = res.reply || "Done.";
    return true;
  } catch (e) {
    reply.hidden = false;
    reply.className = "reply error";
    reply.textContent = e.message;
    return false;
  }
}

$("#ask-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const input = $("#ask-input");
  const command = input.value.trim();
  if (!command) return;
  await withBusy($("#ask-form"), () => sendCommand(command));
  input.select();
});

function renderQuick() {
  const box = $("#quick-tiles");
  box.replaceChildren();
  if (!state.quick.length) {
    box.append(h("div", { class: "empty", style: "grid-column: 1/-1" },
      h("strong", {}, "No quick commands"), "Add your favourite commands for one-click access."));
    return;
  }
  for (const q of state.quick) {
    const tile = h("button", { class: "tile", title: q.command },
      h("span", { class: "ti" }, svgIcon(q.icon)),
      h("span", {}, h("strong", {}, q.label), h("small", {}, q.command)));
    tile.onclick = () => withBusy(tile, async () => { if (await sendCommand(q.command)) toast(`Sent “${q.label}”`); });
    box.append(tile);
  }
}

async function loadQuick() {
  state.quick = await api("GET", "/api/quick-commands");
  renderQuick();
}

/* ----- quick command editor ----- */
function quickRow(q = { label: "", command: "", icon: "spark" }) {
  const row = h("div", { class: "quick-row" },
    h("input", { placeholder: "Label", value: q.label, "data-k": "label" }),
    h("input", { placeholder: "turn off the office lights", value: q.command, "data-k": "command" }),
    iconBtn("trash", "Remove", () => row.remove()));
  row.dataset.id = q.id || "";
  row.dataset.icon = q.icon || "spark";
  return row;
}
$("#edit-quick").onclick = () => {
  $("#quick-rows").replaceChildren(...state.quick.map(quickRow));
  $("#quick-dialog").showModal();
};
$("#quick-add").onclick = () => $("#quick-rows").append(quickRow());
$("#quick-dialog").addEventListener("close", async () => {
  if ($("#quick-dialog").returnValue !== "save") return;
  const items = $$(".quick-row", $("#quick-rows")).map((r) => ({
    id: r.dataset.id, icon: r.dataset.icon,
    label: $("[data-k=label]", r).value, command: $("[data-k=command]", r).value,
  }));
  try { state.quick = await api("PUT", "/api/quick-commands", items); renderQuick(); toast("Quick commands saved"); }
  catch (e) { toast(e.message, true); }
});

/* ----- speakers ----- */
let castTimer = null;
let castConnecting = false;

function castIcon(d) { return d.type === "group" ? "group" : d.type === "cast" ? "tv" : "speaker"; }

function castCard(d) {
  const card = h("div", { class: "card", dataset: { id: d.id } });
  const vol = h("input", { type: "range", min: 0, max: 100, step: 1, "aria-label": "Volume" });
  const out = h("output", {});
  const muteBtn = iconBtn("vol", "Mute", null);
  const playBtn = iconBtn("pause", "Play/Pause", null);
  const status = h("small", {});
  const np = h("div", { class: "now-playing", hidden: true });
  const sayInput = h("input", { placeholder: "Say something…", "aria-label": "Message to say" });
  const control = (op, value) => api("POST", `/api/cast/${encodeURIComponent(d.id)}/control`, { op, value })
    .then(() => setTimeout(loadCast, 600)).catch((e) => toast(e.message, true));

  vol.oninput = () => (out.textContent = vol.value + "%");
  vol.onpointerdown = () => (card.dataset.dragging = "1");
  vol.onchange = () => { delete card.dataset.dragging; control("volume", Number(vol.value)); };
  muteBtn.onclick = () => control(card._muted ? "unmute" : "mute");
  playBtn.onclick = () => control(card._playing ? "pause" : "play");

  card.append(
    h("div", { class: "card-top" },
      h("span", { class: "ti" }, svgIcon(castIcon(d))),
      h("div", { class: "meta" }, h("strong", {}, d.name), status)),
    np,
    h("div", { class: "volume" }, muteBtn, vol, out),
    h("div", { class: "controls" },
      iconBtn("prev", "Previous", () => control("previous")),
      playBtn,
      iconBtn("next", "Next", () => control("next")),
      iconBtn("stop", "Stop", () => control("stop")),
      h("span", { style: "flex:1" }),
      iconBtn("chat", "Say a message", () => { sayForm.hidden = !sayForm.hidden; if (!sayForm.hidden) sayInput.focus(); })),
  );
  const sayForm = h("form", { class: "say", hidden: true, onsubmit: (e) => {
    e.preventDefault();
    if (!sayInput.value.trim()) return;
    control("say", sayInput.value.trim()).then(() => toast(`Speaking on ${d.name}`));
    sayInput.value = "";
  } }, sayInput, h("button", { class: "btn small primary" }, "Say"));
  card.append(sayForm);
  card._update = (d) => {
    const parts = [d.model || "Speaker"];
    if (!d.connected) parts.push("connecting…");
    else if (d.app) parts.push(d.app);
    status.textContent = parts.join(" · ");
    if (!card.dataset.dragging && d.volume !== undefined) { vol.value = d.volume; out.textContent = d.volume + "%"; }
    vol.disabled = !d.connected;
    card._muted = d.muted;
    muteBtn.replaceChildren(svgIcon(d.muted ? "mute" : "vol"));
    muteBtn.classList.toggle("on", !!d.muted);
    card._playing = d.player_state === "PLAYING" || d.player_state === "BUFFERING";
    playBtn.replaceChildren(svgIcon(card._playing ? "pause" : "play"));
    np.hidden = !d.title;
    np.replaceChildren(h("strong", {}, d.title || ""), d.artist ? h("span", { class: "muted" }, " · " + d.artist) : "");
  };
  card._update(d);
  return card;
}

function renderCast() {
  const box = $("#cast-cards");
  if (state.info && !state.info.cast.enabled) {
    box.replaceChildren(h("div", { class: "empty", style: "grid-column:1/-1" },
      h("strong", {}, "Speaker control is off"), "Turn it on in Settings to control speakers on your network.",
      h("br"), h("a", { class: "btn", href: "#settings" }, "Open settings")));
    return;
  }
  if (!state.cast.length) {
    if (box.querySelector(".skeleton")) return;
    box.replaceChildren(h("div", { class: "empty", style: "grid-column:1/-1" },
      h("strong", {}, "No speakers found yet"),
      "Google Home / Nest speakers on the same network appear here automatically. ",
      "If yours don't show up, add their IP addresses in Settings."));
    return;
  }
  const existing = new Map($$(".card", box).map((c) => [c.dataset.id, c]));
  const ordered = state.cast.map((d) => {
    const c = existing.get(d.id);
    if (c) { c._update(d); return c; }
    return castCard(d);
  });
  box.replaceChildren(...ordered);
}

async function loadCast() {
  try { state.cast = await api("GET", "/api/cast/devices"); } catch { state.cast = []; }
  renderCast();
  if (!castConnecting && state.cast.some((d) => !d.connected)) {
    castConnecting = true;
    api("POST", "/api/cast/connect").then((list) => { state.cast = list; renderCast(); })
      .catch(() => {}).finally(() => (castConnecting = false));
  }
}

$("#rescan-cast").onclick = async () => {
  $("#cast-cards").replaceChildren(h("div", { class: "skeleton" }), h("div", { class: "skeleton" }));
  await api("POST", "/api/cast/rescan", {}).catch((e) => toast(e.message, true));
  setTimeout(loadCast, 3500);
};

/* ----- Home Assistant tiles ----- */
const HA_ICONS = { light: "bulb", switch: "switch", fan: "fan", lock: "lock", climate: "thermo", cover: "blinds",
  scene: "spark", script: "list", media_player: "speaker", automation: "bolt", input_boolean: "switch", button: "run", vacuum: "home" };

async function loadHA() {
  const sec = $("#ha-section");
  if (!state.info?.homeassistant.configured) { sec.hidden = true; return; }
  sec.hidden = false;
  try { state.ha = await api("GET", "/api/ha/entities"); }
  catch (e) {
    $("#ha-tiles").replaceChildren(h("div", { class: "empty", style: "grid-column:1/-1" }, h("strong", {}, "Couldn't load devices"), e.message));
    return;
  }
  const box = $("#ha-tiles");
  box.replaceChildren(...state.ha.filter((e) => !["automation"].includes(e.domain)).map((e) => {
    const on = ["on", "open", "unlocked", "playing", "heat", "cool"].includes(e.state);
    const t = h("button", { class: "tile" + (on ? " on" : ""), title: e.entity_id },
      h("span", { class: "ti" }, svgIcon(HA_ICONS[e.domain] || "spark")),
      h("span", {}, h("strong", {}, e.name), h("small", {}, e.state)));
    t.onclick = () => withBusy(t, async () => {
      try { await api("POST", "/api/ha/toggle", { entity_id: e.entity_id }); setTimeout(loadHA, 500); }
      catch (err) { toast(err.message, true); }
    });
    return t;
  }));
}

function refreshHome() {
  setGreeting();
  loadQuick().catch((e) => toast(e.message, true));
  loadCast();
  loadHA();
  clearInterval(castTimer);
  castTimer = setInterval(() => { if (state.view === "home" && !document.hidden) loadCast(); }, 5000);
}

/* ================= automations ================= */
async function loadRules() {
  state.rules = await api("GET", "/api/rules").catch((e) => (toast(e.message, true), []));
  renderRules();
}

function triggerText(t) {
  const meta = TRIGGERS[t.type] || { label: t.type };
  return t.app ? `${meta.label}: ${t.app}` : meta.label;
}

function renderRules() {
  const box = $("#rules-list");
  if (!state.rules.length) {
    box.replaceChildren(h("div", { class: "empty" },
      h("strong", {}, "No automations yet"),
      "For example: when Steam opens, dim the living room lights and set the speaker to 30%. When the PC shuts down, turn off the office lights.",
      h("br"),
      h("button", { class: "btn primary", onclick: () => openRuleEditor() }, svgIcon("plus"), "Create your first automation")));
    return;
  }
  box.replaceChildren(...state.rules.map((r) => {
    const triggers = r.triggers || [];
    const meta = TRIGGERS[triggers[0]?.type] || { icon: "bolt", cls: "" };
    const toggle = h("input", { type: "checkbox", class: "switch", checked: r.enabled, title: "Enabled", "aria-label": "Enabled" });
    toggle.onchange = async () => {
      try { await api("PUT", `/api/rules/${r.id}`, { enabled: toggle.checked }); r.enabled = toggle.checked; renderRules(); }
      catch (e) { toast(e.message, true); toggle.checked = !toggle.checked; }
    };
    const runBtn = iconBtn("run", "Run now", () => withBusy(runBtn, async () => {
      try { await api("POST", `/api/rules/${r.id}/run`); toast(`Ran “${r.name}” — see Activity for results`); }
      catch (e) { toast(e.message, true); }
    }));
    return h("div", { class: "rule" + (r.enabled ? "" : " disabled") },
      h("span", { class: "ti " + meta.cls }, svgIcon(meta.icon)),
      h("div", { class: "body" },
        h("strong", {}, r.name),
        h("div", { class: "flow" },
          ...triggers.slice(0, 3).flatMap((t, i) => [i ? h("span", {}, "or") : null,
            h("span", { class: "tag " + (TRIGGERS[t.type]?.cls || "") }, triggerText(t))]),
          triggers.length > 3 ? h("span", {}, `or ${triggers.length - 3} more`) : null,
          "→",
          ...r.actions.slice(0, 3).map((a) => h("span", { class: "tag" }, svgIcon(ACTIONS[a.type]?.icon || "spark"), ACTIONS[a.type]?.summary(a) || a.type)),
          r.actions.length > 3 ? h("span", {}, `+${r.actions.length - 3} more`) : null,
          r.delay_sec ? h("span", {}, `· after ${r.delay_sec}s`) : null)),
      runBtn,
      iconBtn("edit", "Edit", () => openRuleEditor(r)),
      iconBtn("trash", "Delete", async () => {
        if (!confirm(`Delete “${r.name}”?`)) return;
        await api("DELETE", `/api/rules/${r.id}`).catch((e) => toast(e.message, true));
        loadRules();
      }),
      toggle);
  }));
}

/* ----- rule editor ----- */
let editing = null;

async function loadApps() {
  try { state.apps = await api("GET", "/api/processes"); } catch { state.apps = []; }
  const names = new Set(state.apps.map((a) => a.name.toLowerCase()));
  state.rules.forEach((r) => (r.triggers || []).forEach((t) => t.app && names.add(t.app)));
  $("#apps-list").replaceChildren(...[...names].sort().map((n) => h("option", { value: n })));
}

function openRuleEditor(rule) {
  editing = rule ? structuredClone(rule)
    : { name: "", enabled: true, triggers: [{ type: "app_open" }], delay_sec: 0, cooldown_sec: 0, actions: [ACTIONS.assistant.make()] };
  // Editor state: which trigger types are selected, and the apps for app triggers.
  editing._sel = new Set(editing.triggers.map((t) => t.type));
  editing._apps = { app_open: [], app_close: [] };
  editing.triggers.forEach((t) => t.app && editing._apps[t.type]?.push(t.app));
  $("#rule-title").textContent = rule ? "Edit automation" : "New automation";
  $("#rule-name").value = editing.name;
  $("#rule-delay").value = editing.delay_sec || 0;
  $("#rule-cooldown").value = editing.cooldown_sec || 0;
  $("#rule-error").hidden = true;
  renderTriggers();
  renderActions();
  loadApps();
  if (state.info?.homeassistant.configured && !state.ha.length) api("GET", "/api/ha/entities").then((x) => (state.ha = x)).catch(() => {});
  $("#rule-dialog").showModal();
}
$("#new-rule").onclick = () => openRuleEditor();

const APP_FIELD_LABEL = { app_open: "Apps that trigger when they open", app_close: "Apps that trigger when they close" };

function renderTriggers() {
  $("#trigger-grid").replaceChildren(...Object.entries(TRIGGERS).map(([type, m]) => {
    const on = editing._sel.has(type);
    return h("button", { type: "button", class: "trigger-opt" + (on ? " selected" : ""), title: m.hint,
      "aria-pressed": on ? "true" : "false",
      onclick: () => { on ? editing._sel.delete(type) : editing._sel.add(type); renderTriggers(); } },
      h("span", { class: "row", style: "width:100%" }, svgIcon(m.icon), checkMark()), m.label);
  }));
  $("#app-fields").replaceChildren(...["app_open", "app_close"].filter((t) => editing._sel.has(t)).map((type) => {
    const input = h("input", { list: "apps-list", placeholder: "spotify.exe, vlc.exe", value: editing._apps[type].join(", ") });
    input.oninput = () => (editing._apps[type] = splitApps(input.value));
    const pick = h("button", { type: "button", class: "btn" }, "Pick running app");
    pick.onclick = () => openAppPicker((name) => {
      if (!editing._apps[type].includes(name)) editing._apps[type].push(name);
      input.value = editing._apps[type].join(", ");
    });
    return h("label", { class: "field" },
      h("span", {}, APP_FIELD_LABEL[type], " ", h("small", { class: "muted" }, "(process names, comma separated)")),
      h("div", { class: "row" }, input, pick));
  }));
}

function checkMark() {
  const s = svgIcon("check");
  s.classList.add("check");
  return s;
}

const splitApps = (text) => [...new Set(text.split(/[,;\n]+/).map((s) => s.trim().toLowerCase()).filter(Boolean))];

/** Turn the editor's selection into the "triggers" list the API expects. */
function collectTriggers() {
  const out = [];
  for (const type of Object.keys(TRIGGERS)) {
    if (!editing._sel.has(type)) continue;
    if (type in editing._apps) {
      if (!editing._apps[type].length) throw new Error(`Add at least one app for “${TRIGGERS[type].label}”.`);
      editing._apps[type].forEach((app) => out.push({ type, app }));
    } else out.push({ type });
  }
  if (!out.length) throw new Error("Pick at least one trigger.");
  return out;
}

function field(label, input) { return h("label", { class: "field" }, h("span", {}, label), input); }
function bind(input, obj, key, transform = (v) => v, after) {
  input.addEventListener("input", () => { obj[key] = transform(input.value); after && after(); });
  return input;
}

function actionEditor(a, i, ctx) {
  const list = ctx.list;
  const rerender = () => renderSteps(ctx);
  const meta = ACTIONS[a.type];
  const fields = [];
  if (a.type === "assistant") {
    fields.push(field("Command", bind(h("input", { value: a.command || "", placeholder: "turn off the office lights" }), a, "command")));
  } else if (a.type === "cast") {
    const dl = "cast-dl-" + ctx.container.slice(1) + i;
    const op = h("select", {}, ...Object.entries(CAST_OPS).map(([k, v]) => h("option", { value: k, selected: a.op === k }, v)));
    op.onchange = () => { a.op = op.value; if (op.value === "volume") a.value = 30; else if (["say", "play_url"].includes(op.value)) a.value = ""; else delete a.value; rerender(); };
    fields.push(h("div", { class: "grid2" },
      field("Speaker", h("div", {}, bind(h("input", { value: a.device || "", placeholder: "Kitchen speaker", list: dl }), a, "device"),
        h("datalist", { id: dl }, ...state.cast.map((d) => h("option", { value: d.name }))))),
      field("Do", op)));
    if (a.op === "volume") fields.push(field("Volume %", bind(h("input", { type: "number", min: 0, max: 100, value: a.value ?? 30 }), a, "value", Number)));
    if (a.op === "say") fields.push(field("Message", bind(h("input", { value: a.value || "", placeholder: "{app} has started" }), a, "value")));
    if (a.op === "play_url") fields.push(field("Media URL", bind(h("input", { value: a.value || "", placeholder: "https://…/sound.mp3" }), a, "value")));
  } else if (a.type === "ha_service") {
    const dl = "ha-dl-" + ctx.container.slice(1) + i;
    fields.push(h("div", { class: "grid2" },
      field("Service", bind(h("input", { value: a.service || "", placeholder: "light.turn_on" }), a, "service")),
      field("Entity", h("div", {}, bind(h("input", { value: a.entity_id || "", placeholder: "light.desk_lamp", list: dl }), a, "entity_id"),
        h("datalist", { id: dl }, ...state.ha.map((e) => h("option", { value: e.entity_id }, e.name)))))));
  } else if (a.type === "webhook") {
    const m = h("select", {}, ...["POST", "GET", "PUT"].map((x) => h("option", { selected: a.method === x }, x)));
    m.onchange = () => (a.method = m.value);
    fields.push(h("div", { class: "row" }, m, bind(h("input", { value: a.url || "", placeholder: "https://example.com/hook", style: "flex:1;width:auto" }), a, "url")));
    fields.push(field("Body", bind(h("textarea", { rows: 2, value: a.body || "" }), a, "body")));
  } else if (a.type === "wait") {
    fields.push(field("Seconds", bind(h("input", { type: "number", min: 0, max: 600, value: a.seconds ?? 5 }), a, "seconds", Number)));
  }
  const testBtn = h("button", { type: "button", class: "btn small ghost" }, svgIcon("run"), "Test");
  testBtn.onclick = () => withBusy(testBtn, async () => {
    try { await api("POST", "/api/actions/test", a); toast("Action ran successfully"); }
    catch (e) { toast(e.message, true); }
  });
  const move = (d) => { const j = i + d; if (j < 0 || j >= list.length) return; [list[i], list[j]] = [list[j], list[i]]; rerender(); };
  return h("div", { class: "action" },
    h("div", { class: "action-head" }, svgIcon(meta.icon), h("strong", {}, `${i + 1}. ${meta.label}`),
      a.type !== "wait" ? testBtn : null,
      iconBtn("up", "Move up", () => move(-1), { disabled: i === 0 }),
      iconBtn("down", "Move down", () => move(1), { disabled: i === list.length - 1 }),
      iconBtn("trash", "Remove", () => { list.splice(i, 1); rerender(); })),
    ...fields);
}

/** Renders an editable list of actions. ctx = {container, adder, list, exclude?, empty?}. */
function renderSteps(ctx) {
  const box = $(ctx.container);
  box.replaceChildren(...ctx.list.map((a, i) => actionEditor(a, i, ctx)));
  if (!ctx.list.length) box.append(h("p", { class: "muted small" }, ctx.empty || "Add at least one action below."));
  $(ctx.adder).replaceChildren(...Object.entries(ACTIONS).filter(([type]) => !(ctx.exclude || []).includes(type)).map(([type, m]) =>
    h("button", { type: "button", class: "chip", onclick: () => { ctx.list.push(m.make()); renderSteps(ctx); } }, "+ " + m.label)));
}

const ruleSteps = { container: "#actions-list", adder: "#add-action", get list() { return editing.actions; } };
function renderActions() { renderSteps(ruleSteps); }

$("#rule-form").addEventListener("submit", async (e) => {
  const submitter = e.submitter?.value;
  if (submitter !== "save") return;
  e.preventDefault();
  editing.name = $("#rule-name").value.trim();
  editing.delay_sec = Number($("#rule-delay").value) || 0;
  editing.cooldown_sec = Number($("#rule-cooldown").value) || 0;
  try {
    const { _sel, _apps, ...body } = editing;
    body.triggers = collectTriggers();
    delete body.trigger;
    if (body.id) await api("PUT", `/api/rules/${body.id}`, body);
    else await api("POST", "/api/rules", body);
    $("#rule-dialog").close();
    toast("Automation saved");
    loadRules();
  } catch (err) {
    $("#rule-error").hidden = false;
    $("#rule-error").textContent = err.message;
  }
});

/* ----- app picker ----- */
function renderAppList() {
  const q = $("#app-search").value.toLowerCase();
  $("#app-list").replaceChildren(...state.apps.filter((a) => !q || a.name.toLowerCase().includes(q) || a.exe.toLowerCase().includes(q))
    .map((a) => h("li", {}, h("button", { type: "button", onclick: () => {
      const pick = appPicked;
      $("#app-dialog").close();
      if (pick) pick(a.name.toLowerCase());
    } }, h("strong", {}, a.name), h("small", {}, a.exe)))));
}
let appPicked = null;
async function openAppPicker(onPick) {
  appPicked = onPick;
  $("#app-search").value = "";
  $("#app-list").replaceChildren(h("li", { class: "muted small" }, "Loading…"));
  $("#app-dialog").showModal();
  await loadApps();
  renderAppList();
  $("#app-search").focus();
}
$("#app-search").oninput = renderAppList;

/* ----- simulate ----- */
$("#sim-type").replaceChildren(...Object.entries(TRIGGERS).map(([k, m]) => h("option", { value: k }, m.label)));
$("#sim-type").onchange = () => ($("#sim-app-field").hidden = !$("#sim-type").value.startsWith("app_"));
$("#simulate-btn").onclick = () => { loadApps(); $("#sim-type").onchange(); $("#sim-dialog").showModal(); };
$("#sim-dialog").addEventListener("close", async () => {
  if ($("#sim-dialog").returnValue !== "fire") return;
  try {
    await api("POST", "/api/events/simulate", { type: $("#sim-type").value, app: $("#sim-app").value });
    toast("Event fired — check Activity");
  } catch (e) { toast(e.message, true); }
});

/* ================= activity ================= */
const KIND_ICON = { event: "bolt", action: "send", system: "info" };

function feedItem(item, isNew) {
  const icon = item.level === "error" ? "alert" : item.level === "success" ? "check" : KIND_ICON[item.kind] || "info";
  const det = Object.entries(item.details || {}).filter(([k]) => k !== "action")
    .map(([k, v]) => `${k}: ${Array.isArray(v) ? v.join(", ") : typeof v === "object" ? JSON.stringify(v) : v}`).join(" · ");
  const ts = new Date(item.ts * 1000);
  return h("li", { class: `k-${item.kind} l-${item.level}` + (isNew ? " new" : ""), dataset: { kind: item.kind, level: item.level } },
    h("span", { class: "ti" }, svgIcon(icon)),
    h("div", { class: "msg" }, item.message, det ? h("div", { class: "det" }, det) : null),
    h("time", { datetime: ts.toISOString(), title: ts.toLocaleString() }, ts.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", second: "2-digit" })));
}

function matchesFilter(item) {
  const f = state.feedFilter;
  return f === "all" || (f === "error" ? item.level === "error" : item.kind === f);
}

function renderFeed() {
  const items = state.feed.filter(matchesFilter).slice(-300).reverse();
  $("#feed").replaceChildren(...(items.length ? items.map((i) => feedItem(i)) : [h("li", { class: "empty-li" }, "Nothing here yet.")]));
}

$("#activity-filter").addEventListener("click", (e) => {
  const chip = e.target.closest(".chip");
  if (!chip) return;
  state.feedFilter = chip.dataset.filter;
  $$(".chip", $("#activity-filter")).forEach((c) => c.classList.toggle("active", c === chip));
  renderFeed();
});

function updateBadge() {
  const b = $("#activity-badge");
  b.hidden = !state.unread;
  b.textContent = state.unread > 99 ? "99+" : state.unread;
}

function connectStream() {
  const status = $("#conn-status");
  const es = new EventSource("/api/activity/stream");
  es.onopen = () => { status.className = "status-line ok"; status.lastChild.textContent = "Running"; };
  es.onerror = () => { status.className = "status-line bad"; status.lastChild.textContent = "Disconnected — retrying"; };
  es.onmessage = (msg) => {
    const item = JSON.parse(msg.data);
    if (state.feed.some((x) => x.id === item.id)) return;
    state.feed.push(item);
    if (state.feed.length > 600) state.feed.splice(0, 100);
    if (state.view !== "activity") { state.unread++; updateBadge(); }
    if (matchesFilter(item)) {
      const feed = $("#feed");
      feed.querySelector(".empty-li")?.remove();
      feed.prepend(feedItem(item, true));
    }
    if (item.level === "error" && Date.now() > quietUntil) toast(item.message, true);
  };
}

/* ================= settings ================= */
async function loadState() {
  try { state.info = await api("GET", "/api/state"); } catch (e) { toast(e.message, true); return; }
  const i = state.info;
  const ga = i.assistant;
  $("#ga-pill").textContent = ga.signed_in ? "Connected" : ga.signing_in ? "Waiting for sign-in…" : ga.client_secret ? "Sign-in needed" : "Not set up";
  $("#ga-pill").className = "pill " + (ga.signed_in ? "ok" : ga.client_secret ? "warn" : "");
  const steps = $$(".steps li");
  steps[0].classList.toggle("done", ga.client_secret);
  steps[1].classList.toggle("done", ga.signed_in);
  $("#ga-secret-label").textContent = ga.client_secret ? "Replace JSON" : "Upload JSON";
  $("#ga-signin").textContent = ga.signed_in ? "Sign in again" : ga.signing_in ? "Waiting…" : "Sign in";
  $("#ga-signin").disabled = !ga.client_secret || ga.signing_in;
  $("#ga-signout").hidden = !ga.signed_in;
  $("#ga-language").value = ga.language;
  $("#ga-error").hidden = !ga.auth_error;
  $("#ga-error").textContent = ga.auth_error || "";
  if (ga.signing_in) setTimeout(loadState, 2000);

  $("#cast-enabled").checked = i.cast.enabled;
  $("#cast-hosts").value = (i.cast.known_hosts || []).join(", ");
  $("#ha-url").value = i.homeassistant.url || "";
  $("#ha-pill").textContent = i.homeassistant.configured ? "Configured" : "Off";
  $("#ha-pill").className = "pill " + (i.homeassistant.configured ? "ok" : "");
  $("#autostart").checked = i.settings.start_with_windows;
  $("#paused").checked = i.settings.automations_paused;
  $("#automations-toggle").checked = !i.settings.automations_paused;
  $("#poll").value = String(i.settings.process_poll_interval);
  if (!$("#poll").value) $("#poll").value = "2";
  $("#version").textContent = `${i.name} v${i.version}`;
  if (i.data_dir) $("#data-dir").textContent = i.data_dir + "\\backups";
}

$("#ga-secret").onchange = async (e) => {
  const file = e.target.files[0];
  if (!file) return;
  try { await api("POST", "/api/assistant/client-secret", { content: await file.text() }); toast("OAuth client saved"); }
  catch (err) { toast(err.message, true); }
  e.target.value = "";
  loadState();
};
$("#ga-signin").onclick = async () => {
  try { await api("POST", "/api/assistant/signin"); toast("Complete sign-in in your browser"); } catch (e) { toast(e.message, true); }
  loadState();
};
$("#ga-signout").onclick = async () => { await api("POST", "/api/assistant/signout"); loadState(); };
$("#ga-language").onchange = async () => { await api("PUT", "/api/assistant/settings", { language: $("#ga-language").value }); toast("Language saved"); };
$("#ga-help").onclick = (e) => { e.preventDefault(); $("#ga-help-box").open = true; $("#ga-help-box").scrollIntoView({ behavior: "smooth" }); };

$("#cast-save").onclick = async () => {
  try {
    await api("POST", "/api/cast/rescan", { enabled: $("#cast-enabled").checked, known_hosts: $("#cast-hosts").value.split(/[,\s]+/).filter(Boolean) });
    toast("Saved — rescanning for speakers");
    loadState();
  } catch (e) { toast(e.message, true); }
};
$("#cast-enabled").onchange = () => $("#cast-save").click();

$("#ha-save").onclick = async () => {
  try {
    await api("PUT", "/api/ha/settings", { url: $("#ha-url").value, token: $("#ha-token").value });
    $("#ha-token").value = "";
    toast("Home Assistant saved");
    loadState();
  } catch (e) { toast(e.message, true); }
};
$("#ha-test").onclick = async () => {
  try { const r = await api("POST", "/api/ha/test"); toast(`Home Assistant: ${r.message}`); } catch (e) { toast(e.message, true); }
};
$("#ha-clear").onclick = async () => { await api("PUT", "/api/ha/settings", { clear: true }); loadState(); };

async function saveSetting(body) {
  try { await api("PUT", "/api/settings", body); } catch (e) { toast(e.message, true); }
  loadState();
}
$("#autostart").onchange = () => saveSetting({ start_with_windows: $("#autostart").checked });
$("#paused").onchange = () => saveSetting({ automations_paused: $("#paused").checked });
$("#automations-toggle").onchange = () => saveSetting({ automations_paused: !$("#automations-toggle").checked });
$("#poll").onchange = () => saveSetting({ process_poll_interval: Number($("#poll").value) });

/* ================= backup & restore ================= */
$("#backup-export").onclick = async () => {
  try {
    const res = await fetch("/api/backup");
    if (!res.ok) throw new Error(`Export failed (${res.status})`);
    const name = (res.headers.get("Content-Disposition") || "").match(/filename="([^"]+)"/)?.[1] || "google-home-client-backup.json";
    const url = URL.createObjectURL(new Blob([await res.text()], { type: "application/json" }));
    const a = h("a", { href: url, download: name });
    document.body.append(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    toast(`Exported ${name}`);
  } catch (e) { toast(e.message, true); }
};

$("#backup-import").onchange = async (e) => {
  const file = e.target.files[0];
  e.target.value = "";
  if (!file) return;
  const mode = $("#backup-mode").value;
  let backup;
  try { backup = JSON.parse(await file.text()); }
  catch { toast("That file isn't valid JSON.", true); return; }
  const n = (backup.automations || []).length;
  const msg = mode === "replace"
    ? `Replace ALL your automations, quick commands and settings with the ${n} automation(s) in “${file.name}”?`
    : `Add or update ${n} automation(s) from “${file.name}”?`;
  if (!confirm(msg)) return;
  try {
    const r = await api("POST", "/api/backup", { backup, mode });
    toast(`Imported ${r.automations} automation(s) and ${r.quick_commands} quick command(s)`);
    state.rules = await api("GET", "/api/rules");
    loadQuick().catch(() => {});
    loadState();
  } catch (err) { toast(err.message, true); }
};

/* ================= boot ================= */
(async function boot() {
  hydrateIcons();
  await loadState();
  state.rules = await api("GET", "/api/rules").catch(() => []);
  state.feed = await api("GET", "/api/activity").catch(() => []);
  renderFeed();
  connectStream();
  showView(location.hash.slice(1) || "home");
  setInterval(() => { if (document.visibilityState === "visible" && state.view !== "settings") api("GET", "/api/state").then((i) => {
    state.info = i; $("#automations-toggle").checked = !i.settings.automations_paused; }).catch(() => {}); }, 10000);
})();
