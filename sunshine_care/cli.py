# SPDX-License-Identifier: GPL-3.0-or-later
"""sunshine-care skeleton: `lint` and `fix --id` against fixes.d. Other verbs of spec 7.1 are added by their owners."""
import argparse, sys, os, json
from . import registry
from .events import Emitter
from .ladder import run_fix
from .vocab import EXIT
from .present import Presenter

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
    pres = None if (a.events or a.json) else Presenter(out)   # people get the UX library's rendering, machines get JSON
    em = Emitter(out if a.events else None, on_event=pres.event if pres else None)
    try: order = registry.plan_order(fixes, a.id)
    except ValueError as e: print(f"sunshine-care: {e}", file=sys.stderr); return EXIT["usage"]
    ctx = {"root": os.geteuid() == 0, "net": True, "tty": sys.stdin.isatty(), "yes": a.yes, "dry_run": a.dry_run}
    ctx["check_runner"] = primitives.check_runner([fixes[f] for f in order], ctx)
    res = primitives.Resolver()
    results = [run_fix(fixes[f], ctx, em, res, primitives.verify) for f in order]
    bad = [r for r in results if r["state"] not in ("verified", "skipped")]
    rc = EXIT["ok"] if not bad else (EXIT["attention"] if all(r["state"] == "manual" for r in bad) else EXIT["issues"])
    status = "success" if not bad else ("needs-attention" if rc == EXIT["attention"] else "failed")
    doc = {"schema": 1, "verb": "fix", "status": status, "exit": rc, "fixes": results, "checks": primitives.checks_after([fixes[f] for f in order], ctx),
           "counts": {"not_needed": sum(r["state"] == "skipped" for r in results), "fixed": sum(r["state"] == "verified" for r in results), "failed": len(bad) if rc != EXIT["attention"] else 0, "manual": len(bad) if rc == EXIT["attention"] else 0}}
    em.emit("run.end", status=status, exit=rc, counts=doc["counts"])
    if a.json: print(json.dumps(doc), file=out)
    elif pres: pres.final(doc)
    return rc
