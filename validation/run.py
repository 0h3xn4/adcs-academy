"""Run the validation: ``python -m validation.run [m03] [name] [-v]``."""

from __future__ import annotations

import argparse
import importlib
import json
import sys
import time
from pathlib import Path

from validation import core, tools

MODULES = ["m01", "m02", "m03", "m04", "m05", "m06", "m07", "m08", "m09", "m10"]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("module", nargs="?", default="")
    ap.add_argument("name", nargs="?", default="")
    ap.add_argument("-v", action="store_true", help="print every check, not only the failed ones")
    ap.add_argument("-o", metavar="FILE", help="write the results as JSON")
    a = ap.parse_args(argv)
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
        Path(a.o).write_text(json.dumps({"versions": tools.versions(),
                                         "results": [r.dict() for r in results]}, indent=1) + "\n")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
