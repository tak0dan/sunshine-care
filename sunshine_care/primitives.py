# SPDX-License-Identifier: GPL-3.0-or-later
"""Registry of primitives (L1). Empty in the skeleton: REPAIR adds sc_pkg/sc_boot/..., AUTOMATION adds sc_unit/selfheal.
A primitive is fn(args, ctx) -> (ok, info). Register with @primitive("sc_boot.rebuild_initramfs")."""
PRIMITIVES = {}

def primitive(name):
    def deco(fn): PRIMITIVES[name] = fn; return fn
    return deco

def verify(fx, ctx):
    """Default verifier: asks ctx['check_runner'](check_id). Without a check adapter the answer is False (unverified), never a guess."""
    chk = ctx.get("check_runner")
    return bool(chk and all(chk(c) for c in fx.get("fixes", [])))


import importlib

class Resolver:
    """dict-like view for the ladder: registered primitives first, then "module:name" -> module.care_rung(name, args, ctx).
    An import error or a missing care_rung gives None (the rung is reported unavailable, the ladder goes on)."""
    def __init__(self, table=None): self.table = PRIMITIVES if table is None else table

    def get(self, run, default=None):
        if run in self.table: return self.table[run]
        if ":" not in run: return default
        mod, name = run.split(":", 1)
        try: fn = importlib.import_module(mod).care_rung
        except Exception: return default
        f = lambda args, ctx: fn(name, args, ctx)
        f.plans = True  # care_rung contract: with ctx['dry_run'] it changes nothing and may return info['plan'] (argv lists)
        return f


def check_runner(fixes, ctx):
    """Combines the care_check_runner(ctx) factories of every module a fix refers to; unknown check -> False (never a guess)."""
    runners = []
    for fx in fixes:
        for s in fx.get("strategy", []):
            if ":" in s.get("run", ""):
                try: r = importlib.import_module(s["run"].split(":", 1)[0]).care_check_runner(ctx)
                except Exception: continue
                if r not in runners: runners.append(r)
    return lambda check_id: any(_safe(r, check_id) for r in runners)

def _safe(r, c):
    try: return bool(r(c))
    except Exception: return False


def checks_after(fixes, ctx):
    """check.result rows for the checks the fixes refer to, from each module's care_checks(ids, ctx) (health schema-1 rows, normalised).
    No module or an error gives [] (the document just has no per-check rows)."""
    by_mod = {}
    for fx in fixes:
        mods = {s["run"].split(":", 1)[0] for s in fx.get("strategy", []) if ":" in s.get("run", "")}
        for m in mods: by_mod.setdefault(m, []).extend(fx.get("fixes", []))
    rows = []
    for m, ids in by_mod.items():
        try: got = importlib.import_module(m).care_checks(sorted(set(ids)), ctx)
        except Exception: continue
        for r in got or []:
            r = dict(r); r["result"] = r.get("result") or r.get("status")
            rows.append(r)
    return rows
