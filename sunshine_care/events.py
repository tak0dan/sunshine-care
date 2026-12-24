# SPDX-License-Identifier: GPL-3.0-or-later
"""NDJSON event emitter (spec sec 7.2) and the monotonic stage clock (duration rule)."""
import json, time, uuid, datetime
from . import SCHEMA

MAX_DURATION_S = 24 * 3600


class Clock:
    """Monotonic timer; pause() while waiting for the user so waiting never counts as work."""
    def __init__(self):
        self._t0 = time.monotonic(); self._paused = None; self._lost = 0.0

    def pause(self):
        if self._paused is None: self._paused = time.monotonic()

    def resume(self):
        if self._paused is not None:
            self._lost += time.monotonic() - self._paused; self._paused = None

    def elapsed(self):
        now = self._paused if self._paused is not None else time.monotonic()
        d = now - self._t0 - self._lost
        return None if d < 0 or d > MAX_DURATION_S else round(d, 3)  # null, never a bogus "34228s"


class Emitter:
    def __init__(self, stream=None, journal=None, run=None, on_event=None):
        self.on_event = on_event
        self.stream, self.journal, self.run, self.seq = stream, journal, run or str(uuid.uuid4()), 0
        self.events = []

    def emit(self, type_, **fields):
        self.seq += 1
        ev = {"schema": SCHEMA, "ts": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
              "run": self.run, "seq": self.seq, "type": type_, **fields}
        self.events.append(ev)
        line = json.dumps(ev, ensure_ascii=False)
        for f in (self.stream, self.journal):
            if f is not None:
                try: f.write(line + "\n"); f.flush()
                except OSError: pass  # a full disk or closed pipe never stops a repair
        if self.on_event:
            try: self.on_event(ev)
            except Exception: pass  # presentation never stops a repair
        return ev
