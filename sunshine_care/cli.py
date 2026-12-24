# SPDX-License-Identifier: GPL-3.0-or-later
"""sunshine-care skeleton: `lint` and `fix --id` against fixes.d. Other verbs of spec 7.1 are added by their owners."""
import argparse, sys, os, json
from . import registry
from .events import Emitter
from .ladder import run_fix
from .vocab import EXIT

DEFAULT_DIRS = ("/usr/share/sunshine/fixes.d", "/etc/sunshine/fixes.d")


def main(argv=None, stdout=None):
    out = stdout or sys.stdout
    ap = argparse.ArgumentParser(prog="sunshine-care")
    ap.add_argument("verb", choices=["lint", "fix"])
    ap.add_argument("--id", action="append", default=[])
    ap.add_argument("--dir", action="append", default=[])
    ap.add_argument("--events", action="store_true"); ap.add_argument("--json", action="store_true")
    ap.add_argument("--dry-run", action="store_true"); ap.add_argument("--yes", action="store_true")
    a = ap.parse_args(argv)
    fixes, errs = registry.load(a.dir or [d for d in DEFAULT_DIRS if os.path.isdir(d)])
    if a.verb == "lint":
        errs += registry.lint(fixes)
        for e in errs: print(e, file=out)
        return EXIT["issues"] if errs else EXIT["ok"]
    from . import primitives
    em = Emitter(out if a.events else None)
    try: order = registry.plan_order(fixes, a.id)
    except ValueError as e: print(f"sunshine-care: {e}", file=sys.stderr); return EXIT["usage"]
    ctx = {"root": os.geteuid() == 0, "net": True, "tty": sys.stdin.isatty(), "yes": a.yes, "dry_run": a.dry_run}
    results = [run_fix(fixes[f], ctx, em, primitives.PRIMITIVES, primitives.verify) for f in order]
    if a.json: print(json.dumps({"schema": 1, "verb": "fix", "fixes": results}), file=out)
    bad = [r for r in results if r["state"] != "verified"]
    return EXIT["ok"] if not bad else (EXIT["attention"] if all(r["state"] == "manual" for r in bad) else EXIT["issues"])
