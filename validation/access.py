"""The pages of the desktop app against WCAG 2.2 AA with axe-core: ``python -m validation.access axe.min.js``.

axe-core is the checker that browsers' developer tools and many companies use. It finds only the
rules that a program can test. This needs the extras ``test`` and ``ui`` and Playwright's Chromium.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RULES = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]


def start(course: Path):
    for name in ("graders", "lessons", "projects"):
        shutil.copytree(ROOT / name, course / name, ignore=shutil.ignore_patterns("__pycache__", "*.ipynb"))
    shutil.copytree(ROOT / "adcs_academy" / "stubs", course / "workspace")
    (course / "workspace" / "__init__.py").write_text("", encoding="utf-8")
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    env = dict(os.environ, ADCS_ACADEMY_ROOT=str(course), ADCS_ACADEMY_PROGRESS_DIR=str(course / "progress"),
               PYTHONPATH=str(course), JUPYTER_RUNTIME_DIR=str(course / ".runtime"))
    root = ["--allow-root"] if hasattr(os, "geteuid") and os.geteuid() == 0 else []
    with open(course / "server.log", "w", encoding="utf-8") as log:
        proc = subprocess.Popen([sys.executable, "-m", "adcs_academy.cli", "app", "--no-browser", "--port",
                                 str(port), "--token", "check", *root], cwd=course, env=env, stdout=log,
                                stderr=subprocess.STDOUT)
    direct = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    for _ in range(120):
        try:
            direct.open(f"http://127.0.0.1:{port}/api/status?token=check", timeout=2)
            return proc, f"http://127.0.0.1:{port}/adcs-academy?token=check"
        except OSError:
            time.sleep(0.5)
    proc.kill()
    raise SystemExit((course / "server.log").read_text(encoding="utf-8"))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("axe", help="axe.min.js of the npm package axe-core")
    ap.add_argument("-o", metavar="FILE", help="write the results as JSON")
    a = ap.parse_args(argv)
    from playwright.sync_api import sync_playwright
    axe = Path(a.axe).read_text(encoding="utf-8")
    out, bad = [], 0
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as p:
        proc, url = start(Path(tmp) / "course")
        try:
            browser = p.chromium.launch()
            for scheme in ("light", "dark"):
                page = browser.new_page(viewport={"width": 1280, "height": 860}, color_scheme=scheme)
                page.goto(url)
                page.wait_for_selector("section.module")

                def check(name, page=page, scheme=scheme):
                    page.evaluate(axe)
                    r = page.evaluate("t => axe.run(document, {iframes: false, runOnly: t})", RULES)
                    viol = [f"{v['id']}: {v['nodes'][0]['target']}" for v in r["violations"]]
                    out.append({"page": name, "scheme": scheme, "rules_passed": len(r["passes"]), "violations": viol,
                                "for_a_person": {v["id"]: len(v["nodes"]) for v in r["incomplete"]}})
                    print(f"{'FAIL' if viol else 'ok  '} {scheme:5} {name:9} {len(r['passes'])} rules", *viol)
                    return len(viol)

                for mid in page.eval_on_selector_all("#tree .tree-mod", "bs => bs.map((b) => b.dataset.id)"):
                    page.click(f"#tree .tree-mod[data-id={mid}]")
                    page.wait_for_selector(f"section.module[data-id={mid}]")
                    bad += check(mid)
                page.click("#tab-lectures")
                page.wait_for_timeout(500)
                bad += check("lectures")
                page.click("#help-toggle")
                bad += check("help")
                version = page.evaluate("axe.version")
                page.close()
            browser.close()
        finally:
            proc.terminate()
            proc.wait(timeout=20)
    print(f"axe-core {version}: {len(out)} pages, {bad} violations")
    if a.o:
        Path(a.o).write_text(json.dumps({"axe": version, "pages": out}, indent=1) + "\n", encoding="utf-8")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
