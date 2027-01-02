"""Self-tests of the desktop app's build files (desktop/). The app itself is
built and run by .github/workflows/desktop.yml."""

import importlib.util
import json
import re
from pathlib import Path

import adcs_academy
from adcs_academy.carry_over import OLD
from adcs_academy.paths import repo_root

DESKTOP = repo_root() / "desktop"


def _module(name):
    spec = importlib.util.spec_from_file_location(name, DESKTOP / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_app_version_is_the_course_version():
    assert _module("build_bundle").version() == adcs_academy.__version__


def test_bundle_pins_zig_from_the_constraints():
    text = (repo_root() / "constraints.txt").read_text(encoding="utf-8")
    pin = re.search(r"^ziglang==(\S+)", text, re.M).group(1)
    assert _module("build_bundle").pinned("ziglang") == pin


def test_drop_tk_removes_tcl_tk_only(tmp_path):
    keep = ["bin/python3", "lib/libpython3.12.so", "lib/python3.12/json/__init__.py",
            "lib/python3.12/lib-dynload/_ssl.cpython-312-x86_64-linux-gnu.so",
            "lib/python3.12/site-packages/matplotlib/__init__.py"]
    drop = ["lib/libtcl9.0.so", "lib/libtcl9tk9.0.so", "lib/tcl9.0/init.tcl", "lib/tk9.0/tk.tcl",
            "lib/itcl4.3.5/libtcl9itcl4.3.5.so", "lib/thread3.0.4/libtcl9thread3.0.4.so",
            "lib/python3.12/lib-dynload/_tkinter.cpython-312-x86_64-linux-gnu.so",
            "lib/python3.12/tkinter/__init__.py", "lib/python3.12/idlelib/idle.py",
            "lib/python3.12/turtle.py"]
    for f in keep + drop:
        (tmp_path / f).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / f).write_text("x")
    _module("build_bundle").drop_tk(tmp_path)
    assert all((tmp_path / f).exists() for f in keep)
    assert not any((tmp_path / f).exists() for f in drop)


def test_tauri_config():
    conf = json.loads((DESKTOP / "src-tauri" / "tauri.conf.json").read_text(encoding="utf-8"))
    assert conf["bundle"]["resources"] == {"resources/python/": "python/", "resources/course/": "course/"}
    assert (DESKTOP / "src-tauri" / conf["build"]["frontendDist"] / "index.html").is_file()
    assert conf["app"]["security"]["csp"], "the start page needs a content security policy"
    assert conf["bundle"]["windows"]["nsis"]["installMode"] == "currentUser"  # no admin rights
    for icon in conf["bundle"]["icon"]:
        assert (DESKTOP / "src-tauri" / icon).is_file(), icon
    # Without these the Windows setup .exe and uninstaller show the NSIS default icon.
    nsis = conf["bundle"]["windows"]["nsis"]
    assert nsis["installerIcon"] == nsis["uninstallerIcon"] == "icons/icon.ico"
    assert "icons/icon.ico" in conf["bundle"]["icon"]


def test_the_app_is_adcs_academy_and_replaces_the_old_one():
    """Owner, 2026-12-27: only the name ADCS Academy. Up to 0.29 the app had another name; an
    update must not leave two apps (.github/scripts/update_from_old_name.sh tests the real thing)."""
    conf = json.loads((DESKTOP / "src-tauri" / "tauri.conf.json").read_text(encoding="utf-8"))
    assert conf["productName"] == conf["bundle"]["publisher"] == "ADCS Academy"
    assert conf["identifier"] == "io.github.adcs-academy.desktop"
    deb = conf["bundle"]["linux"]["deb"]
    assert deb["conflicts"] == deb["replaces"] == deb["provides"] == [OLD]
    hooks = (DESKTOP / "src-tauri" / "nsis" / "hooks.nsh").read_text(encoding="utf-8")
    assert f'!define OLD_NAME "{OLD}"' in hooks
    assert "/DELETEAPPDATA" not in "".join(ln for ln in hooks.splitlines() if not ln.strip().startswith(";"))
    main = (DESKTOP / "src-tauri" / "src" / "main.rs").read_text(encoding="utf-8")
    assert '.title("ADCS Academy")' in main and "carry_over::course_folder(" in main
    page = (DESKTOP / "ui" / "index.html").read_text(encoding="utf-8")
    assert "<title>ADCS Academy</title>" in page and "<h1>ADCS Academy</h1>" in page


def test_course_pages_get_no_tauri_api():
    """Only the bundled start page may use Tauri, and only its events: the
    pages from the local Python server (remote URLs) get no capability."""
    cap = json.loads((DESKTOP / "src-tauri" / "capabilities" / "default.json").read_text(encoding="utf-8"))
    assert "remote" not in cap
    assert cap["permissions"] == ["core:event:default"]
    # They may zoom the window and set it to light or dark, no more.
    course = json.loads((DESKTOP / "src-tauri" / "capabilities" / "course-zoom.json").read_text(encoding="utf-8"))
    assert course["permissions"] == ["core:webview:allow-set-webview-zoom", "core:window:allow-set-theme"]


def test_server_listens_on_localhost_only():
    main = (DESKTOP / "src-tauri" / "src" / "main.rs").read_text(encoding="utf-8")
    assert "\"--token\"" in main and "random_token()" in main
    assert "0.0.0.0" not in main


def test_icon_source_is_the_adcs_academy_logo():
    """desktop/icon.svg (the source of every app icon) shows the logo of the
    README and the Android app: each shape of the logo is in it."""
    logo = (repo_root() / "docs" / "img" / "adcs-academy-logo.svg").read_text(encoding="utf-8")
    shapes = re.findall(r' d="([^"]+)"', logo)
    icon = (DESKTOP / "icon.svg").read_text(encoding="utf-8")
    assert shapes and all(d in icon for d in shapes)


def _icon_frames():
    from PIL import Image

    icons = DESKTOP / "src-tauri" / "icons"
    frames = {name: Image.open(icons / name) for name in
              ("32x32.png", "128x128.png", "128x128@2x.png", "icon.png")}
    frames["ui/icon.png"] = Image.open(DESKTOP / "ui" / "icon.png")
    ico = Image.open(icons / "icon.ico")
    sizes = sorted(ico.info["sizes"])
    assert sizes == [(px, px) for px in (16, 24, 32, 48, 64, 256)], sizes
    for size in sizes:
        ico.size = size
        ico.load()
        frames[f"icon.ico {size[0]} px"] = ico.copy()
    return frames


def test_every_app_icon_is_the_same_picture():
    """make_icons.py draws all icon files from desktop/icon.svg: none may
    still show an older icon (the installer, .exe and taskbar use icon.ico,
    Linux the PNGs, the start page ui/icon.png)."""
    from PIL import Image, ImageChops, ImageStat

    frames = {k: v.convert("RGBA") for k, v in _icon_frames().items()}
    big = frames["icon.png"]
    assert big.size == (512, 512)
    assert big.getpixel((0, 0))[3] == 0, "transparent corners (rounded square)"
    # The satellite's solar panel blue (#3D8BFF) of the ADCS Academy icon.
    assert any(abs(r - 0x3D) + abs(g - 0x8B) + abs(b - 0xFF) < 12 and a == 255
               for _, (r, g, b, a) in big.getcolors(512 * 512))
    ref = big.resize((16, 16), Image.Resampling.LANCZOS)
    for name, im in frames.items():
        small = im.resize((16, 16), Image.Resampling.LANCZOS)
        diff = ImageStat.Stat(ImageChops.difference(small, ref)).mean
        assert max(diff) < 8, (name, diff)
