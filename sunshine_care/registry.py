# SPDX-License-Identifier: GPL-3.0-or-later
"""Fix registry loader, planner order and lint (spec sec 4)."""
import tomllib, pathlib
from .vocab import KIND, RISK

REQUIRED = ("id", "fixes", "risk")


def load(dirs):
    """Read every *.toml in the directories. A broken file is reported, never fatal: returns (fixes, errors)."""
    fixes, errors = {}, []
    for d in dirs:
        for p in sorted(pathlib.Path(d).glob("*.toml")):
            try:
                with open(p, "rb") as f: data = tomllib.load(f)
            except (OSError, tomllib.TOMLDecodeError) as e:
                errors.append(f"{p.name}: cannot read: {e}"); continue
            data["_file"] = p.name
            if data.get("id") in fixes: errors.append(f"{p.name}: duplicate fix id {data.get('id')}")
            fixes[data.get("id", p.stem)] = data
    return fixes, errors


def lint(fixes, check_ids=None, known_commands=None):
    """Returns error strings; empty = clean. known_commands: commands some package provides (None = not checked)."""
    err = []
    for fid, fx in fixes.items():
        def e(msg): err.append(f"{fx.get('_file', fid)}: {fid}: {msg}")
        for k in REQUIRED:
            if k not in fx: e(f"missing '{k}'")
        if fx.get("risk", "none") not in RISK: e(f"bad risk {fx.get('risk')!r}")
        st = fx.get("strategy") or []
        if not st: e("no strategies"); continue
        ids = [s.get("id") for s in st]
        if len(set(ids)) != len(ids) or None in ids: e("strategy ids missing or duplicated")
        for s in st:
            if s.get("kind") not in KIND: e(f"strategy {s.get('id')}: bad kind {s.get('kind')!r}")
            if s.get("kind") == "manual":
                if not s.get("steps"): e(f"strategy {s.get('id')}: manual rung without steps")
            elif not s.get("run"): e(f"strategy {s.get('id')}: no 'run'")
            elif fx.get("risk") in ("medium", "high") and "undo" not in s:
                e(f"strategy {s.get('id')}: risk>=medium needs 'undo' (or undo = \"none: <reason>\")")
            if known_commands is not None:
                for c in s.get("commands", []):
                    if c not in known_commands: e(f"strategy {s.get('id')}: command {c!r} is provided by no package")
        if st[-1].get("kind") != "manual": e("last strategy must be kind=manual")
        if "verify" not in fx and not fx.get("fixes"): e("no verify and no triggering check to re-run")
        if check_ids is not None:
            for c in fx.get("fixes", []):
                if c not in check_ids: e(f"unknown check id {c!r}")
        for d in fx.get("depends_on", []):
            if d not in fixes: e(f"depends_on unknown fix {d!r}")
    return err + _cycles(fixes)


def _cycles(fixes):
    out, state = [], {}
    def visit(n, path):
        if state.get(n) == 2: return
        if state.get(n) == 1: out.append("dependency cycle: " + " -> ".join(path + [n])); return
        state[n] = 1
        for d in fixes.get(n, {}).get("depends_on", []):
            if d in fixes: visit(d, path + [n])
        state[n] = 2
    for n in fixes: visit(n, [])
    return out


_RO = {r: i for i, r in enumerate(RISK)}

def plan_order(fixes, wanted):
    """Dependencies first, then lower risk first. Raises ValueError on an unknown id."""
    seen, order = set(), []
    risk = lambda x: _RO.get(fixes.get(x, {}).get("risk", "none"), 0)
    def visit(n):
        if n in seen: return
        if n not in fixes: raise ValueError(f"unknown fix {n}")
        seen.add(n)
        for d in sorted(fixes[n].get("depends_on", []), key=risk): visit(d)
        order.append(n)
    for n in sorted(wanted, key=risk): visit(n)
    return order
