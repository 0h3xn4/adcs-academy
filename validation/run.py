"""Run the validation: ``python -m validation.run [m03] [name] [-v]``.

``python -m validation.run -j 4 -o validation/results.json`` runs everything in four processes
and writes the file that the report is made from (``python -m validation.report``).
"""

from __future__ import annotations

import argparse
import importlib
import json
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from validation import core, tools

MODULES = ["m01", "m02", "m03", "m04", "m05", "m06", "m07", "m08", "m09", "m10"]


def write(path, rows):
    from adcs_academy import __version__
    Path(path).write_text(json.dumps({"course": __version__, "date": time.strftime("%Y-%m-%d"),
                                      "versions": tools.versions(), "results": rows}, indent=1) + "\n",
                          encoding="utf-8")


def parallel(jobs, out):
    """Each module, and the files x_*.py, in a process of its own."""
    start = time.time()
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(jobs) as pool:
        def one(part):
            f = Path(tmp) / f"{part}.json"
            r = subprocess.run([sys.executable, "-m", "validation.run", part, "-o", str(f)],
                               capture_output=True, text=True)
            print(f"{part}: {r.stdout}", end="" if r.returncode in (0, 1) else r.stderr, flush=True)
            return json.loads(f.read_text(encoding="utf-8"))["results"]
        # x is the longest part: it starts first
        parts = dict(zip(["x", *MODULES], pool.map(one, ["x", *MODULES])))
    rows, seen = [], set()
    for part in [*MODULES, "x"]:
        for r in parts[part]:
            key = (r["area"], r["module"], r["item"])
            if key not in seen:
                seen.add(key)
                rows.append(r)
    bad = [r for r in rows if not r["ok"]]
    print(f"{len(rows) - len(bad)} of {len(rows)} checks agree, {sum(r['cases'] for r in rows)} "
          f"comparisons, {time.time() - start:.0f} s")
    if out:
        write(out, rows)
    return 1 if bad else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("module", nargs="?", default="")
    ap.add_argument("name", nargs="?", default="")
    ap.add_argument("-v", action="store_true", help="print every check, not only the failed ones")
    ap.add_argument("-o", metavar="FILE", help="write the results as JSON")
    ap.add_argument("-j", type=int, metavar="N", help="run everything in N processes")
    a = ap.parse_args(argv)
    if a.j:
        return parallel(a.j, a.o)
    mods = [m for m in MODULES if not a.module or m == a.module]
    here = Path(__file__).parent
    for m in mods:
        for f in sorted(here.glob(f"{m}*.py")):
            importlib.import_module(f"validation.{f.stem}")
    if not a.module or a.module == "x":
        for f in sorted(here.glob("x_*.py")):
            importlib.import_module(f"validation.{f.stem}")

    def only(mod, item):
        return a.module in ("", "x", mod) and a.name in item
    start, results = time.time(), []
    for runner in (core.run_drills, core.run_derivs, core.run_checks)[2 if a.module == "x" else 0:]:
        for r in runner(only):
            results.append(r)
            if a.v or not r.ok:
                print(f"{'ok  ' if r.ok else 'FAIL'} {r.module} {r.item:28} {r.tool:34.34} n={r.cases:<4} "
                      f"diff={r.diff:.1e} worst={r.worst:.2g} {r.seconds}s", flush=True)
                for f in r.failures:
                    print("     " + f.replace("\n", "\n     "), flush=True)
    bad = [r for r in results if not r.ok]
    print(f"{len(results) - len(bad)} of {len(results)} checks agree, {sum(r.cases for r in results)} "
          f"comparisons, {time.time() - start:.0f} s")
    if a.o:
        rows = [{k: v for k, v in r.dict().items() if k != "seconds"} for r in results]
        for r in rows:            # enough digits to read; fewer changes from one computer to the next
            r["worst"], r["diff"] = float(f"{r['worst']:.2g}"), float(f"{r['diff']:.1e}")
        write(a.o, rows)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
