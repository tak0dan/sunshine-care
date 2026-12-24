# SPDX-License-Identifier: GPL-3.0-or-later
"""Front-door verbs that route to the existing tools (spec sec 7.1, migration steps 3-5). Each verb has an ordered list of candidate
commands; the first one that exists runs. When none exists the answer is the guided "framework damaged" message (exit 4), never a traceback."""
import json, os, shutil, subprocess, sys
from .vocab import EXIT

STATE = os.environ.get("SUNSHINE_CARE_STATE", "/var/lib/sunshine/care")

# verb -> [(command, provider package, argv builder)]: engine-native first once it exists, then the legacy tool
ROUTES = {
    "check":    [("sunshine-health", "sunshine-health", lambda rest: rest)],
    "update":   [("sunshine-update", "sunshine-update", lambda rest: rest)],
    "restore":  [("sunshine-snapshot", "sunshine-snapshot", lambda rest: rest or ["list"])],
    "restore-points": [("sunshine-snapshot", "sunshine-snapshot", lambda rest: rest or ["list"])],
    "selfheal": [("sunshine-selfheal", "sunshine-care or sunshine-base", lambda rest: rest or ["verify"])],
}


def guided(verb, cmd, pkg, out=None):
    out = out or sys.stderr
    print(f"sunshine-care {verb}: the helper '{cmd}' is not installed (it comes from {pkg}).\n"
          f"  Install it:   sudo pacman -S --needed {pkg.split(' or ')[0]}\n"
          f"  Or check the framework: sunshine-care self-test", file=out)
    return EXIT["damaged"]


def route(verb, rest, run=subprocess.call):
    for cmd, pkg, build in ROUTES[verb]:
        path = shutil.which(cmd)
        if path:
            return run([path] + build(rest))
    cmd, pkg, _ = ROUTES[verb][0]
    return guided(verb, cmd, pkg)


def status(rest, out=None):
    """Cached last result in one file read; no tool is started (spec 7.3, the tray reads the same file)."""
    out = out or sys.stdout
    try:
        with open(os.path.join(STATE, "last.json")) as f: doc = json.load(f)
    except (OSError, ValueError):
        doc = {"schema": 1, "verb": "status", "status": "idle", "exit": 0, "note": "no check has run yet: sunshine-care check"}
    if "--json" in rest: print(json.dumps(doc), file=out)
    else: print(f"{doc.get('status', 'idle')}" + (f" ({doc['note']})" if doc.get("note") else ""), file=out)
    return int(doc.get("exit", 0))


def report(rest, run=subprocess.run, out=None):
    """Report without personal data: the health check as JSON through care_ui.report; without care_ui a minimal summary."""
    out = out or sys.stdout
    path = shutil.which("sunshine-health")
    if not path: return guided("report", "sunshine-health", "sunshine-health")
    p = run([path, "--json"], capture_output=True, text=True)
    try: health = json.loads(p.stdout)
    except ValueError: print("sunshine-care report: the health check gave no result.", file=sys.stderr); return EXIT["unverified"]
    from . import present
    cu, _ = present._load()
    if cu:
        try: print(cu.report(cu.adapt_health(health), os.environ.get("SUNSHINE_VERSION", "")), end="", file=out); return EXIT["ok"]
        except Exception: pass
    print("sunshine-care report (minimal): " + str(health.get("summary") or health.get("counts") or "see sunshine-health"), file=out)
    return EXIT["ok"]


def self_test(out=None):
    """What the front door can reach: helper tools and framework files. Exit 4 when something required is absent."""
    out = out or sys.stdout
    need = {"sunshine-health": "sunshine-health", "sunshine-update": "sunshine-update", "sunshine-snapshot": "sunshine-snapshot (optional)",
            "sunshine-selfheal": "selfheal (framework)", "pacman": "pacman"}
    missing = []
    for cmd, who in need.items():
        ok = shutil.which(cmd) is not None
        print(f"  {'ok     ' if ok else 'missing'} {cmd}  [{who}]", file=out)
        if not ok and "optional" not in who: missing.append(cmd)
    print("framework: " + ("complete" if not missing else "missing " + ", ".join(missing)), file=out)
    return EXIT["ok"] if not missing else EXIT["damaged"]
