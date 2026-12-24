# sunshine-care

The system care framework of Sunshine OS: updating, health checks, repair, self-repair, hooks and restore points behind one front door, `sunshine-care`.

Status: under construction. The design is in [FRAMEWORK-SPEC.md](https://github.com/tak0dan/SunshineOS/blob/main/docs/FRAMEWORK-SPEC.md) in the SunshineOS repository.

Licence: GPL-3.0-or-later.

## Layout (skeleton)
- `sunshine_care/` engine: `events.py` (NDJSON emitter, monotonic clock), `registry.py` (fix loader, lint, plan order), `ladder.py` (ordered strategies with verify), `primitives.py` (where REPAIR/AUTOMATION register `sc_*` functions), `cli.py` (`lint`, `fix --id`).
- `fixes.d/` registry content; `example-demo.toml` is the template.
- Tests: `python3 -I -m unittest discover -s tests`. Lint: `python3 -I -m sunshine_care lint --dir fixes.d`.
