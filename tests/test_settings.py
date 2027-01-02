"""The Settings window of the home screen and what its settings do.

The browser tests need ADCS_ACADEMY_UI=1, as those of test_app.py.
"""

import io
import json
import urllib.error

import pytest

from adcs_academy import drills, state
from adcs_academy.app import lectures, prefs, updates
from test_app import (_FAKE_TAURI, _post, _session, _tmp_progress, app_server,  # noqa: F401
                      browser, lecture_root, ui)


@pytest.fixture
def own_prefs(tmp_path, monkeypatch):
    monkeypatch.setattr(prefs, "repo_root", lambda: tmp_path)


# ---- what the settings do ---------------------------------------------------------------------

def test_reset_keeps_places_and_marks(own_prefs):
    prefs.save({"theme": "dark", "zoom": 1.5, "lecture_speed": 1.5, "review_limit": 5, "update_check": False, "tree_w": 300,
                "lecture_positions": {"m01.L1": 60}, "lectures_watched": ["m01.L2"]})
    after = prefs.reset()
    assert all(after[k] == prefs.KEYS[k][1] for k in prefs.SETTINGS) and prefs.load() == after
    assert after["lecture_positions"] == {"m01.L1": 60} and after["lectures_watched"] == ["m01.L2"]


@pytest.mark.parametrize("size,asked", [(5, 5), (0, 18), (15, 15)])
def test_review_asks_as_many_problems_as_set(own_prefs, monkeypatch, size, asked):
    prefs.save({"review_limit": size})
    ids = [f"m01.c{i}" for i in range(18)]
    got = []
    monkeypatch.setattr(drills, "known_due", lambda day=None: (ids, []))
    monkeypatch.setattr(drills, "interleave", list)
    monkeypatch.setattr(drills, "run_concepts", lambda c, *a, **k: got.extend(c) or (0, 0))
    drills.review()
    assert len(got) == asked
    got.clear()
    drills.review(limit=2)             # -n on the command line wins
    assert len(got) == 2


def test_update_check_setting_and_check_now(own_prefs, tmp_path, monkeypatch):
    monkeypatch.setenv("ADCS_ACADEMY_DESKTOP", "1")
    monkeypatch.delenv("ADCS_ACADEMY_NO_UPDATE_CHECK", raising=False)
    calls = []

    def fetch():
        calls.append(1)
        return {"tag": "v99.0.0", "url": updates.RELEASES_PAGE}

    prefs.save({"update_check": False})
    cache = tmp_path / "c.json"
    assert not updates.check(cache, fetch=fetch)["enabled"] and not calls
    assert updates.check(cache, fetch=fetch, ask=True)["newer"]
    updates.check(cache, fetch=fetch, ask=True)
    assert len(calls) == 2             # asked both times: no daily limit
    monkeypatch.setenv("ADCS_ACADEMY_NO_UPDATE_CHECK", "1")
    assert not updates.check(cache, fetch=fetch, ask=True)["available"] and len(calls) == 2


# ---- all lectures offline ----------------------------------------------------------------------

class _Answer(io.BytesIO):
    headers = {"Content-Length": "4"}


@pytest.fixture
def small_videos(lecture_root, monkeypatch):  # noqa: F811
    """Three videos of 4 bytes on a disk with room."""
    table = {lid: lectures.Video(1.0, 4, "b", "s", [], []) for lid in ("m01.L1", "m01.L2", "m01.L3")}
    monkeypatch.setattr(lectures, "video_table", lambda: table)
    monkeypatch.setattr(lectures, "listing", lambda: [{"lectures": [{"id": lid} for lid in table]}])
    monkeypatch.setattr(lectures, "in_clone", lambda lid: False)
    monkeypatch.setattr(lectures, "ROOM", 0)
    return lecture_root


def _opener(fail=()):
    def opener(req, timeout):
        if any(name in req.full_url for name in fail):
            raise OSError("no network")
        return _Answer(b"abcd")
    return opener


def test_keep_all_lectures_goes_on_where_it_stopped(small_videos):
    vtt = lambda url: b"WEBVTT\n"  # noqa: E731
    out = lectures.download_all(_opener(fail=["m01-L2"]), vtt, wait=True)
    assert (out["kept"], out["remote"], out["left_bytes"], out["running"]) == (1, 3, 8, False) and out["error"]
    out = lectures.download_all(_opener(), vtt, wait=True)
    assert (out["kept"], out["bytes"], out["left_bytes"], out["error"]) == (3, 12, 0, None)
    assert len(list(lectures.folder().glob("*.vtt"))) == 3       # the subtitles too
    out = lectures.delete_all()
    assert (out["kept"], out["bytes"]) == (0, 0)


def test_keep_all_lectures_stops(small_videos):
    def opener(req, timeout):
        assert lectures.cancel_all()          # the learner clicks Stop during the first video
        return _Answer(b"abcd")
    out = lectures.download_all(opener, lambda url: b"WEBVTT\n", wait=True)
    assert (out["kept"], out["running"], out["error"]) == (0, False, None)
    assert not lectures.cancel_all()


def test_keep_all_lectures_needs_room(small_videos, monkeypatch):
    monkeypatch.setattr(lectures, "ROOM", 10 ** 18)
    with pytest.raises(lectures.NoRoom, match="GB free"):
        lectures.download_all(_opener(), wait=True)
    assert not lectures.offline()["running"]


# ---- routes --------------------------------------------------------------------------------------

def test_settings_routes(app_server):  # noqa: F811
    opener, xsrf, page = _session(app_server)
    base = app_server["base"] + "/adcs-academy/api/"
    assert 'data-theme-choice="system"' in page
    _post(opener, xsrf, base + "prefs", {"theme": "dark", "review_limit": 5})
    assert 'data-theme-choice="dark"' in _session(app_server)[2]      # the first paint has the colours
    assert json.loads(_post(opener, xsrf, base + "prefs", {"reset": True}).read())["theme"] == "system"
    assert json.loads(opener.open(base + "offline", timeout=10).read())["videos"] == len(lectures.video_table())
    for path, body, code in (("offline", {"action": "x"}, 400), ("open-folder", {}, 404)):
        with pytest.raises(urllib.error.HTTPError) as exc:            # no folder opens on a server of `adcs-academy app`
            _post(opener, xsrf, base + path, body)
        assert exc.value.code == code
    assert json.loads(_post(opener, xsrf, base + "update", {}).read())["available"] is False


# ---- the window -----------------------------------------------------------------------------------

def _open(browser, srv, tauri=False, desktop=False, **view):  # noqa: F811
    page = browser.new_page(viewport={"width": 1280, "height": 860}, **view)
    if tauri:
        page.add_init_script(_FAKE_TAURI)
    if desktop:
        page.route("**/adcs-academy/api/overview", lambda r: r.fulfill(json={**r.fetch().json(), "desktop": True}))
    page.goto(f"{srv['base']}/adcs-academy?token={srv['token']}")
    page.wait_for_selector("section.module")
    return page


def _saved(page):
    return page.evaluate("fetch('adcs-academy/api/prefs').then((r) => r.json())")


@pytest.fixture
def clean(app_server):  # noqa: F811
    yield
    opener, xsrf, _ = _session(app_server)
    _post(opener, xsrf, app_server["base"] + "/adcs-academy/api/prefs", {"reset": True})
    _post(opener, xsrf, app_server["base"] + "/adcs-academy/api/prefs", {"lab_theme": "system"})
    _post(opener, xsrf, app_server["base"] + "/adcs-academy/api/goal", {"minutes": 0})


@ui
def test_theme_changes_the_page_the_window_and_jupyterlab(browser, app_server, clean):  # noqa: F811
    page = _open(browser, app_server, tauri=True, color_scheme="light")
    page.click("#tab-lab")
    lab = page.frame_locator("#lab")
    lab.locator("body[data-jp-theme-light=true]").wait_for(state="attached", timeout=20000)
    page.click("#settings-open")
    page.get_by_role("radio", name="Dark").check()
    assert page.evaluate("getComputedStyle(document.body).backgroundColor") == "rgb(15, 17, 21)"
    lab.locator("body[data-jp-theme-light=false]").wait_for(state="attached", timeout=20000)
    assert page.evaluate("window.__calls.at(-1)") == ["plugin:window|set_theme", {"label": "main", "value": "dark"}]
    page.wait_for_function("fetch('adcs-academy/api/prefs').then((r) => r.json()).then((p) => p.lab_theme === 'dark')")
    page.reload()
    assert page.evaluate("document.documentElement.dataset.theme") == "dark"       # also at the next start
    page.wait_for_selector("section.module")
    page.click("#tab-lab")
    lab.locator("body[data-jp-theme-light=false]").wait_for(state="attached", timeout=20000)
    page.click("#settings-open")
    page.get_by_role("radio", name="As the computer").check()
    lab.locator("body[data-jp-theme-light=true]").wait_for(state="attached", timeout=20000)
    page.emulate_media(color_scheme="dark")
    page.wait_for_function("document.documentElement.dataset.theme === 'dark'")
    lab.locator("body[data-jp-theme-light=false]").wait_for(state="attached", timeout=20000)
    page.wait_for_function("fetch('adcs-academy/api/prefs').then((r) => r.json()).then((p) => p.lab_theme === 'system')")
    page.close()


@ui
def test_settings_work_at_once_and_stay(browser, app_server, clean):  # noqa: F811
    page = _open(browser, app_server, tauri=True, desktop=True)
    page.keyboard.press("Control+Comma")
    dialog = page.get_by_role("dialog", name="Settings")
    dialog.get_by_label("Text size").select_option("1.25")
    dialog.get_by_label("Speed").select_option("1.5")
    dialog.get_by_role("switch", name="Subtitles").check()
    dialog.get_by_label("Problems in one review").select_option("0")
    dialog.get_by_role("switch", name="Look for new versions").uncheck()
    dialog.get_by_label("Weekly goal").fill("90")
    dialog.get_by_label("Weekly goal").press("Tab")
    page.wait_for_function("document.getElementById('goal').textContent.includes('of 90 min')")
    assert page.input_value("#speed") == "1.5" and page.evaluate("document.getElementById('video').playbackRate") == 1.5
    saved = _saved(page)
    assert {k: saved[k] for k in ("zoom", "lecture_speed", "subtitles", "review_limit", "update_check")} == {
        "zoom": 1.25, "lecture_speed": 1.5, "subtitles": True, "review_limit": 0, "update_check": False}
    dialog.get_by_label("Weekly goal").fill("1.5")
    dialog.get_by_label("Weekly goal").press("Tab")
    assert "Not saved" in page.inner_text("#set-goal-note")
    dialog.get_by_role("button", name="Reset settings").click()
    page.wait_for_function("document.getElementById('settings-note').textContent.includes('as at the start')")
    assert page.input_value("#set-speed") == "1" and page.input_value("#set-goal") == "90"     # the goal is progress
    assert _saved(page)["review_limit"] == 15
    page.keyboard.press("Escape")
    assert not dialog.is_visible()
    page.close()


@ui
def test_offline_lectures_in_settings(browser, app_server):  # noqa: F811
    """The row says what a download needs, shows its progress, and asks before it deletes."""
    page = _open(browser, app_server)
    now = {"videos": 52, "remote": 52, "kept": 0, "bytes": 0, "left_bytes": 1_500_000_000, "running": False, "error": None}
    steps = {"download": {"kept": 2, "bytes": 60_000_000, "left_bytes": 1_440_000_000, "running": True},
             "cancel": {"running": False}, "delete": {"kept": 0, "bytes": 0, "left_bytes": 1_500_000_000}}
    asked = []

    def answer(route):
        if route.request.method == "POST":
            asked.append(route.request.post_data_json["action"])
            now.update(steps[asked[-1]])
        route.fulfill(json=now)

    page.route("**/adcs-academy/api/offline", answer)
    page.click("#settings-open")
    page.click("#set-offline-get")
    page.wait_for_selector("#set-offline-stop:not([hidden])")
    assert "2 of 52 done, 1.4 GB to go" in page.inner_text("#set-offline-note")
    page.click("#set-offline-stop")
    page.wait_for_selector("#set-offline-delete:not([hidden])")
    page.click("#set-offline-delete")
    assert asked == ["download", "cancel"] and page.inner_text("#set-offline-delete") == "Delete all now?"
    page.click("#set-offline-delete")
    page.wait_for_selector("#set-offline-delete", state="hidden")
    assert asked[-1] == "delete" and page.inner_text("#set-offline-get") == "Keep all offline"
    page.close()


@ui
def test_check_now_and_folder_say_what_happened(browser, app_server):  # noqa: F811
    page = _open(browser, app_server, desktop=True)
    answers = [{"available": True, "enabled": True, "current": "1.0.0", "latest": None, "newer": False, "url": updates.RELEASES_PAGE},
               {"available": True, "enabled": True, "current": "1.0.0", "latest": "1.1.0", "newer": True, "url": updates.RELEASES_PAGE}]
    page.route("**/adcs-academy/api/update", lambda r: r.fulfill(json=answers.pop(0)) if r.request.method == "POST" else r.continue_())
    page.click("#settings-open")
    for words in ("did not answer", "Version 1.1.0 is out"):
        page.click("#set-update-now")
        page.wait_for_function("(w) => document.getElementById('set-update-note').textContent.includes(w)", arg=words)
    page.click("#set-folder-open")                       # this server is not the desktop app: it refuses
    page.wait_for_function("document.getElementById('settings-note').textContent.includes('address shown above')")
    page.close()


@ui
def test_code_editor_button_opens_the_settings_of_jupyterlab(browser, app_server):  # noqa: F811
    page = _open(browser, app_server)
    page.click("#settings-open")
    page.click("#set-lab")
    page.frame_locator("#lab").locator(".jp-SettingsPanel, #setting-editor").first.wait_for(timeout=60000)
    assert page.is_hidden("#settings")
    page.close()


@ui
@pytest.mark.parametrize("scheme", ["light", "dark"])
def test_settings_fit_the_smallest_window(browser, app_server, scheme):  # noqa: F811
    page = browser.new_page(viewport={"width": 800, "height": 560}, color_scheme=scheme)
    page.route("**/adcs-academy/api/overview", lambda r: r.fulfill(json={**r.fetch().json(), "desktop": True}))
    page.goto(f"{app_server['base']}/adcs-academy?token={app_server['token']}")
    page.wait_for_selector("section.module")
    page.click("#settings-open")
    box = page.locator("#settings").bounding_box()
    assert box["y"] >= 0 and box["y"] + box["height"] <= 560
    assert page.evaluate("(() => { const b = document.getElementById('settings-body'); return b.scrollWidth <= b.clientWidth; })()")
    assert page.is_visible("#settings-reset") and page.is_visible("#settings-close")
    page.close()
