// The Settings window of the home screen. It uses the functions of app.js, which loads first.
// Each change works at once and is kept in the course folder (adcs_academy/app/prefs.py). The
// weekly goal is part of the progress (the same field as `adcs-academy goal`).
"use strict";

const REVIEW_SIZES = [5, 10, 15, 20, 30, 0];       // 0: all that are due
const settings = document.getElementById("settings");
const field = (id) => document.getElementById("set-" + id);

field("speed").append(...SPEEDS.map((s) => el("option", { value: s }, s === 1 ? "1 (normal)" : String(s))));
field("review").append(...REVIEW_SIZES.map((n) => el("option", { value: n }, n ? "Up to " + n : "All that are due")));
field("zoom").append(...ZOOM_STEPS.map((z) => el("option", { value: z }, Math.round(z * 100) + " %")));

function openSettings() {
  if (settings.open || document.getElementById("confirm").open) return;
  fillSettings();
  settings.showModal();
  document.getElementById("settings-body").focus();
  document.getElementById("settings-body").scrollTop = 0;
}

function fillSettings() {
  say("Changes work at once.");
  for (const r of settings.querySelectorAll('input[name="theme"]')) r.checked = r.value === prefs.theme;
  field("zoom-row").hidden = !tauri;               // in a browser, the browser's own zoom does this
  showZoomSetting();
  field("speed").value = String(prefs.lecture_speed);
  field("subtitles").checked = prefs.subtitles;
  field("review").value = String(prefs.review_limit);
  field("update").checked = prefs.update_check;
  if (overview) {
    showGoalSetting(overview.goal);
    field("folder").textContent = overview.root;
    field("folder-open").hidden = field("update-row").hidden = !overview.desktop;
    field("update-note").className = "set-note";
    field("update-note").textContent = "Once a day, from GitHub. You have " + overview.version + ".";
  }
  showOffline();
}

function say(text) { document.getElementById("settings-note").textContent = text; }

// A zoom with Ctrl + can be between two steps of the list: the nearest one shows.
function showZoomSetting() {
  field("zoom").value = String(ZOOM_STEPS.reduce((a, b) => (Math.abs(b - zoom) < Math.abs(a - zoom) ? b : a)));
}

// ---- theme --------------------------------------------------------------------------------

// The page, the frame of the desktop window (its title bar and menu) and JupyterLab.
function setTheme(choice) {
  savePref("theme", choice);
  applyTheme();
}

function applyTheme() {
  if (tauri) tauri.invoke("plugin:window|set_theme", { label: "main", value: prefs.theme === "system" ? null : prefs.theme }).catch(() => {});
  window.academyTheme(prefs.theme);
  themeLab();
}

// JupyterLab follows a change of the setting, and keeps a theme that the learner chose in
// JupyterLab itself after that. "As the computer" is JupyterLab's adaptive theme (lab_settings/overrides.json).
let labJob = Promise.resolve();                    // one change after the other
function themeLab() { labJob = labJob.then(themeLabNow); }

async function themeLabNow() {
  const app = labApp();
  if (!app || prefs.lab_theme === prefs.theme) return;
  const want = prefs.theme, { commands } = app;
  const change = "apputils:change-theme", adaptive = "apputils:adaptive-theme";
  try {
    await app.restored;
    if (!commands.hasCommand(change) || !commands.hasCommand(adaptive)) return;
    // Its command returns before the change is done, and a theme set meanwhile would turn it back.
    if (commands.isToggled(adaptive) !== (want === "system")) await commands.execute(adaptive);
    for (let t = 0; commands.isToggled(adaptive) !== (want === "system") && t < TIMING.labThemeLimitMs; t += TIMING.labStartPollMs) {
      await new Promise((r) => setTimeout(r, TIMING.labStartPollMs));
    }
    if (want !== prefs.theme) return;              // the learner chose another one meanwhile: its turn is next
    if (want !== "system") await commands.execute(change, { theme: want === "dark" ? "JupyterLab Dark" : "JupyterLab Light" });
    savePref("lab_theme", want);
  } catch (e) { /* the next start of JupyterLab tries again */ }
}

// ---- weekly goal --------------------------------------------------------------------------

function showGoalSetting(g) {
  field("goal").value = g.minutes || "";
  field("goal-note").className = "set-note";
  field("goal-note").textContent = "Drills, reviews and exams count. This week: " + g.done + " min. Empty: no goal.";
}

async function saveGoalSetting() {
  const input = field("goal"), note = field("goal-note");
  const minutes = input.value.trim() === "" && !input.validity.badInput ? 0 : Number(input.value);
  if (input.validity.badInput || !Number.isInteger(minutes) || minutes < 0 || minutes > 10080) {
    note.className = "set-note bad";
    note.textContent = "Not saved. Type whole minutes, for example 120, or leave it empty.";
    return;
  }
  try {
    const g = await call("goal", { minutes });
    if (overview) overview.goal = g;
    showGoalSetting(g);
    if (!goalOpen) showGoal(g);
    say("Goal saved.");
  } catch (e) {
    note.className = "set-note bad";
    note.textContent = problemText(explain("The goal was not saved.", e));
  }
}

// ---- all lectures offline -----------------------------------------------------------------

let offlinePoll = null, deleteAsked = false;
const gb = (bytes) => (bytes >= 1e9 ? (bytes / 1e9).toFixed(1) + " GB" : Math.round(bytes / 1e6) + " MB");

async function showOffline(state = null) {
  clearTimeout(offlinePoll);
  let s = state;
  try { s = s || await call("offline"); } catch (e) { return; }
  field("offline-row").hidden = !s.remote;         // a git clone has the videos as files
  if (!s.remote) return;
  const left = s.remote - s.kept;
  const note = field("offline-note");
  note.className = "set-note" + (s.error ? " bad" : "");
  note.textContent = s.running ? "Saving… " + s.kept + " of " + s.remote + " done, " + gb(s.left_bytes) + " to go. You can close this window."
    : s.error ? "The download stopped after " + s.kept + " of " + s.remote + " videos. Check your internet connection, then go on."
    : !left ? "All " + s.remote + " videos are saved (" + gb(s.bytes) + ")."
    : s.kept || s.bytes ? s.kept + " of " + s.remote + " videos are saved (" + gb(s.bytes) + "). The rest needs " + gb(s.left_bytes) + "."
    : "The videos stream from GitHub. To keep all " + s.remote + " needs " + gb(s.left_bytes) + ".";
  deleteAsked = false;
  swap("offline-get", !s.running && left > 0, s.kept || s.error ? "Keep the rest" : "Keep all offline");
  swap("offline-stop", s.running, "Stop");
  swap("offline-delete", !s.running && s.bytes > 0, "Delete all");
  if (s.running) offlinePoll = setTimeout(() => { if (settings.open) showOffline(); }, TIMING.downloadPollMs);
}

// Shows or hides a button. The focus goes to the other button, not out of the window.
function swap(id, shown, label) {
  const b = field(id);
  const had = !shown && document.activeElement === b;
  b.hidden = !shown;
  b.disabled = false;
  b.textContent = label;
  if (had) document.getElementById("settings-body").focus();
}

async function offlineAction(action) {
  field("offline-get").disabled = field("offline-stop").disabled = field("offline-delete").disabled = true;
  try {
    await showOffline(await call("offline", { action }));
  } catch (e) {
    await showOffline();
    field("offline-note").className = "set-note bad";
    field("offline-note").textContent = e.status === 409 ? e.message : problemText(explain("That did not work.", e));
  }
  loadLectures();
}

async function deleteOffline() {
  if (!deleteAsked) {                              // a second click does it: the download takes long
    deleteAsked = true;
    field("offline-delete").textContent = "Delete all now?";
    return;
  }
  if (currentLecture) closeLecture();              // Windows cannot delete a file that is open
  await offlineAction("delete");
}

// ---- files and app ------------------------------------------------------------------------

async function openLabSettings() {
  closeSettings();
  showTab("lab");
  const limit = Date.now() + TIMING.labStartLimitMs;
  let app;
  while (!(app = labApp()) && Date.now() < limit) await new Promise((r) => setTimeout(r, TIMING.labStartPollMs));
  if (!app) return;
  await app.restored;
  app.commands.execute("settingeditor:open", { query: "CodeMirror" }).catch(() => {});
}

async function openFolder() {
  try { await call("open-folder", {}); say("The folder opened in your file manager."); }
  catch (e) { say((e.status === 409 ? e.message : "The folder did not open.") + " You find it at the address shown above."); }
}

async function checkNow() {
  const note = field("update-note"), button = field("update-now");
  button.disabled = true;
  note.className = "set-note";
  note.textContent = "Asking GitHub…";
  let u = null;
  try { u = await call("update", {}); } catch (e) { /* as no answer */ }
  button.disabled = false;
  if (!u || !u.available) note.textContent = u ? "The update check is turned off on this computer." : "The course server of this app does not answer.";
  else if (!u.latest) { note.className = "set-note bad"; note.textContent = "GitHub did not answer. Check your internet connection, then try again."; }
  else if (!u.newer) note.textContent = "You have the newest version, " + u.current + ".";
  else note.replaceChildren("Version " + u.latest + " is out (you have " + u.current + "). ",
    el("a", { href: u.url, target: "_blank", rel: "noopener" }, "Download the new version"));
  if (u) showUpdate(u);
}

async function resetSettings() {
  try { prefs = { ...prefs, ...await call("prefs", { reset: true }) }; }
  catch (e) { say(problemText(explain("The settings were not reset.", e))); return; }
  applyTheme();
  showSpeed();
  showSubtitles();
  if (tauri) setZoom(1, false);
  for (const name of Object.keys(SIZERS)) setSize(name, null, false);
  fillSettings();
  say("All settings are as at the start. Your goal, progress and files did not change.");
}

// ---- events -------------------------------------------------------------------------------

document.getElementById("settings-open").addEventListener("click", openSettings);
document.getElementById("settings-close").addEventListener("click", closeSettings);
document.getElementById("settings-reset").addEventListener("click", resetSettings);
settings.addEventListener("click", (ev) => { if (ev.target === settings) closeSettings(); });      // beside the window
settings.addEventListener("close", () => clearTimeout(offlinePoll));
for (const r of settings.querySelectorAll('input[name="theme"]')) r.addEventListener("change", () => setTheme(r.value));
field("zoom").addEventListener("change", (ev) => setZoom(Number(ev.target.value), true));
field("speed").addEventListener("change", (ev) => { savePref("lecture_speed", Number(ev.target.value)); showSpeed(); });
field("subtitles").addEventListener("change", (ev) => { savePref("subtitles", ev.target.checked); showSubtitles(); });
field("review").addEventListener("change", (ev) => savePref("review_limit", Number(ev.target.value)));
field("goal").addEventListener("change", saveGoalSetting);
field("update").addEventListener("change", (ev) => savePref("update_check", ev.target.checked));
field("update-now").addEventListener("click", checkNow);
field("offline-get").addEventListener("click", () => offlineAction("download"));
field("offline-stop").addEventListener("click", () => offlineAction("cancel"));
field("offline-delete").addEventListener("click", deleteOffline);
field("lab").addEventListener("click", openLabSettings);
field("folder-open").addEventListener("click", openFolder);

// Ctrl+, as in other desktop apps. In the JupyterLab frame it stays JupyterLab's own.
window.addEventListener("keydown", (ev) => {
  if (ev.key !== "," || !ev.ctrlKey || ev.altKey || ev.metaKey || ev.shiftKey) return;
  ev.preventDefault();
  if (settings.open) closeSettings(); else openSettings();
});
