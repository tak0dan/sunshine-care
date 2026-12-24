# SPDX-License-Identifier: GPL-3.0-or-later
"""Human output: wires the engine to the UX library (care_ui.event / care_ui.render, from sunshine-base) and falls back to plain lines when
that library or sunshine_ui is missing, so a damaged framework still tells the user what happened (spec sec 5.4)."""
import os, sys

LIB_DIRS = ("SUNSHINE_LIB", "/usr/lib/sunshine", "/usr/local/lib/sunshine")


def _load():
    """Returns (care_ui, ui) or (None, None). Never raises."""
    for d in LIB_DIRS:
        d = os.environ.get(d, "") if d == "SUNSHINE_LIB" else d
        if d and os.path.isdir(d) and d not in sys.path: sys.path.insert(0, d)
    try:
        import care_ui, sunshine_ui
        return care_ui, sunshine_ui.default()
    except Exception:
        return None, None


class Presenter:
    def __init__(self, out=None):
        self.out = out or sys.stdout
        self.cu, self.ui = _load()

    def event(self, ev):
        if self.cu:
            try: self.cu.event(self.ui, ev); return
            except Exception: pass  # a rendering bug must never stop a repair
        t = ev.get("type")
        if t == "strategy" and ev.get("state") not in ("pending", "running"):
            print(f"  {ev.get('n')}/{ev.get('of')} {ev.get('strategy')}: {ev.get('state')}" + (f" ({ev['stderr_tail']})" if ev.get("stderr_tail") else ""), file=self.out)
        elif t == "manual":
            for s in ev.get("steps", []): print("  by hand: " + (s.get("command") or s.get("text") or str(s) if isinstance(s, dict) else str(s)), file=self.out)
        elif t == "fix.start": print(f"Repairing: {ev.get('fix_id')}", file=self.out)

    def final(self, doc):
        if self.cu:
            try: return self.cu.render(self.ui, doc)
            except Exception: pass
        print(f"{doc.get('verb')}: {doc.get('status')}", file=self.out)
        return doc.get("exit", 0)
