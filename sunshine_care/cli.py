# SPDX-License-Identifier: GPL-3.0-or-later
"""sunshine-care front door: `lint` and `fix --id` run in the engine; check, update, restore, selfheal, status, report, self-test route to the
existing tools (router.py) until their engine versions replace them."""
import argparse, sys, os, json
from . import registry
from .events import Emitter
from .ladder import run_fix
from .vocab import EXIT
from .present import Presenter
from . import router

DEFAULT_DIRS = ("/usr/share/sunshine/fixes.d", "/etc/sunshine/fixes.d")


def main(argv=None, stdout=None):
    out = stdout or sys.stdout
    argv = sys.argv[1:] if argv is None else list(argv)
    if argv and argv[0] in router.ROUTES: return router.route(argv[0], argv[1:])   # every flag goes to the tool unchanged
    if argv and argv[0] == "status": return router.status(argv[1:], out)
    if argv and argv[0] == "report": return router.report(argv[1:], out=out)
    if argv and argv[0] == "self-test": return router.self_test(out)
    ap = argparse.ArgumentParser(prog="sunshine-care", epilog="routed verbs: check update restore selfheal status report self-test (flags go to the tool)")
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
