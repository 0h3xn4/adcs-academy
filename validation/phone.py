"""The phone app counts like a computer: ``python -m validation.phone <folder of the unpacked .apk>``.

The app runs the course in Pyodide (Python compiled to WebAssembly). This runs the same problems,
derivations and exams of the app's own course package in that engine, in Chromium (the engine of
Android's WebView), and in CPython, and compares them. Needs the extra ``ui`` and Chromium.
"""

from __future__ import annotations

import argparse
import functools
import http.server
import json
import os
import subprocess
import sys
import tempfile
import threading
import zipfile
from pathlib import Path

# Runs in both engines. The last line is the result.
CODE = '''
import importlib, json, sys
import numpy as np, sympy as sp
from adcs_academy import content, exam
D = importlib.import_module("adcs_academy.derive")
out = {"python": sys.version.split()[0], "problems": {}, "derivations": {}, "exams": {}}
for m in content.MODULES.values():
    for c in m.concepts.values():
        for g in c.generators:
            for s in range(20):
                p = g(np.random.default_rng(1000 + s))
                out["problems"][f"{g.__name__} {s}"] = [
                    p.prompt, np.atleast_1d(np.asarray(p.answer, float)).tolist(), p.atol, p.rtol]
    for d in m.derivations.values():
        f = sp.lambdify([sp.Symbol(s, real=True) for s in d.symbols], D._parse(d.target, d.symbols), "math")
        rng, v = np.random.default_rng(7), []
        for _ in range(12):
            q = d.sampler(rng)
            v.append(float(f(*[float(q.get(k, 0.0)) for k in d.symbols])))
        out["derivations"][d.id] = [v, D.is_correct(d.id, d.target), D.is_correct(d.id, f"({d.target})*1.01")]
    for s in range(10):
        empty = {"concepts": {}, "derivations": {}, "lessons": {}}
        out["exams"][f"{m.id} {s}"] = [q.public() for q in exam.build(m.id, empty, s)]
json.dumps(out, default=str)
'''

LOAD = """async ([code]) => {
  const { loadPyodide } = await import("/pyodide/pyodide.mjs");
  const py = await loadPyodide({ indexURL: location.origin + "/pyodide/" });
  const extra = await (await fetch("/pyodide/extra/index.json")).json();
  await py.loadPackage(["numpy", "scipy", "sympy", `${location.origin}/pyodide/${extra.sgp4}`], { messageCallback: () => {} });
  py.unpackArchive(await (await fetch("/course/python.zip")).arrayBuffer(), "zip", { extractDir: "/home/pyodide/course" });
  py.runPython(`import os, sys
sys.path[:0] = ["/home/pyodide/course/pyapp", "/home/pyodide/course/pyshim", "/home/pyodide/course"]
os.environ["ADCS_ACADEMY_ROOT"] = "/home/pyodide/course"`);
  return py.runPython(code);
}"""


class Quiet(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, ".mjs": "text/javascript",
                      ".wasm": "application/wasm"}

    def log_message(self, *args):
        pass


def phone(www: Path) -> dict:
    from playwright.sync_api import sync_playwright
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(www)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(f"http://127.0.0.1:{server.server_port}/manifest.webmanifest")
        out = json.loads(page.evaluate(LOAD, [CODE]))
        browser.close()
    server.shutdown()
    return out


def computer(www: Path) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        zipfile.ZipFile(www / "course" / "python.zip").extractall(tmp)
        body, last = CODE.rstrip().rsplit("\n", 1)
        env = dict(os.environ, PYTHONPATH=tmp, ADCS_ACADEMY_ROOT=tmp, ADCS_ACADEMY_PROGRESS_DIR=str(Path(tmp) / "progress"))
        r = subprocess.run([sys.executable, "-c", f"{body}\nprint({last})"], cwd=tmp, env=env,
                           capture_output=True, text=True, check=True)
        return json.loads(r.stdout)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("apk", type=Path, help="folder of the unpacked ADCS-Academy.apk")
    a = ap.parse_args(argv)
    www = a.apk / "assets" / "www"
    app, pc = phone(www), computer(www)
    bad, worst = [], 0.0
    for kind in ("problems", "derivations", "exams"):
        if app[kind].keys() != pc[kind].keys() or not pc[kind]:
            bad.append(f"{kind}: not the same list")
    for k, (text, values, atol, rtol) in pc["problems"].items():
        other = app["problems"][k]
        share = max(abs(x - y) / (atol + rtol * abs(x)) for x, y in zip(values, other[1]))
        worst = max(worst, share)
        if text != other[0] or len(values) != len(other[1]) or not share < 1e-3:
            bad.append(f"problem {k}")
    for k, (values, right, wrong) in pc["derivations"].items():
        v, r, w = app["derivations"][k]
        if [right, wrong, r, w] != [True, False, True, False] or any(abs(x - y) > 1e-9 * abs(x) for x, y in zip(values, v)):
            bad.append(f"derivation {k}")
    bad += [f"exam {k}" for k in pc["exams"] if pc["exams"][k] != app["exams"][k]]
    print(f"phone app (Python {app['python']}) against CPython {pc['python']}: {len(pc['problems'])} problems, "
          f"{len(pc['derivations'])} derivations, {len(pc['exams'])} exams; {len(bad)} differ. Largest difference: "
          f"{worst:.1e} of the accepted error.")
    print(*bad[:20], sep="\n")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
