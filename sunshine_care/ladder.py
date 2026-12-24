# SPDX-License-Identifier: GPL-3.0-or-later
"""Ladder executor (spec sec 4 'Execution contract').

primitives: {"sc_boot.rebuild_initramfs": fn(args, ctx) -> (ok, info)}; a missing primitive is a failed strategy, never a crash.
verify: fn(fix, ctx) -> bool (True = the triggering check now reports ok). ctx: net, root, tty, yes, dry_run.
"""
from .events import Clock


def _unmet(fx, s, ctx):
    if "root" in list(fx.get("needs", [])) + list(s.get("needs", [])) and not ctx.get("root", True): return "no-root"
    if s.get("when") == "net" and not ctx.get("net", True): return "no-network"
    return None


def _safe(chk, c):
    try: return bool(chk(c))
    except Exception: return False


def run_fix(fx, ctx, em, primitives, verify, undo_log=None):
    """Runs one fix's ladder. Returns {fix_id, state, ladder:[{strategy,kind,state,error,seconds}], manual}."""
    fid, strategies = fx["id"], fx.get("strategy", [])
    em.emit("fix.start", fix_id=fid, check_ids=fx.get("fixes", []), strategies=[s["id"] for s in strategies])
    ladder, manual, done = [], [], False
    chk = ctx.get("check_runner")
    if chk and fx.get("fixes") and all(_safe(chk, c) for c in fx["fixes"]) and not ctx.get("force"):
        em.emit("fix.skipped", fix_id=fid, why="no-issue")  # the check is already ok: nothing to repair, never a false "fixed"
        return {"fix_id": fid, "state": "skipped", "why": "no-issue", "ladder": [], "manual": []}
    for n, s in enumerate(strategies, 1):
        row = {"strategy": s["id"], "kind": s["kind"], "state": "pending", "error": None, "seconds": 0}
        def put(state, **kw):
            row.update(state=state, error=kw.get("error"))
            em.emit("strategy", fix_id=fid, strategy=s["id"], kind=s["kind"], n=n, of=len(strategies), state=state,
                    exit=kw.get("exit"), stderr_tail=kw.get("error"), skipped_why=kw.get("why"), duration_s=row["seconds"])
        if done: put("skipped", why="earlier-strategy-worked"); ladder.append(row); continue
        if s["kind"] == "manual":
            manual = s.get("steps", [])
            em.emit("manual", fix_id=fid, title_key=s.get("title_key", f"care.fix.{fid}.manual"), steps=manual)
            put("manual"); ladder.append(row); continue
        why = _unmet(fx, s, ctx)
        if why is None and ctx.get("dry_run"): why = "dry-run"
        if why is None and fx.get("risk") == "high" and not ctx.get("yes"): why = "needs-yes"
        if why == "dry-run" and getattr(primitives.get(s["run"]), "plans", False):
            try: info = primitives.get(s["run"])(s.get("args", {}), ctx)[1] or {}   # a planning rung changes nothing when ctx['dry_run'] is true
            except Exception: info = {}
            em.emit("plan.rung", fix_id=fid, strategy=s["id"], plan=info.get("plan", []))
        if why: put("skipped", why=why); ladder.append(row); continue
        put("running")
        clk, fn = Clock(), primitives.get(s["run"])
        try:
            ok, info = (False, {"error": f"primitive {s['run']} not available"}) if fn is None else fn(s.get("args", {}), ctx)
        except Exception as ex:  # a broken strategy must never stop the ladder
            ok, info = False, {"error": f"{type(ex).__name__}: {ex}"}
        row["seconds"] = clk.elapsed()
        if undo_log is not None and ok and "undo" in s: undo_log.append((fid, s["id"], s["undo"]))
        if not ok:
            put("failed", error=(info or {}).get("error", "failed"), exit=(info or {}).get("exit", 1)); ladder.append(row); continue
        try: verified = bool(verify(fx, ctx))
        except Exception: verified = False
        em.emit("verify", fix_id=fid, check=(fx.get("fixes") or [None])[0], result="ok" if verified else "issue",
                state="verified" if verified else "unverified")
        put("verified" if verified else "unverified", exit=0); ladder.append(row)
        done = verified
    state = "verified" if done else ("manual" if manual else "failed")
    em.emit("ladder", fix_id=fid, outcome=[{"strategy": r["strategy"], "state": r["state"]} for r in ladder])
    return {"fix_id": fid, "state": state, "ladder": ladder, "manual": manual}
