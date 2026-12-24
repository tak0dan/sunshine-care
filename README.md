[English](README.md) · [Українська](README.uk.md) · [Español](README.es.md) · [Français](README.fr.md)

# sunshine-care

The engine of the **care framework** of Sunshine OS: updating, health checks, repair, self-repair, hooks and restore points behind one front door, `sunshine-care`. Licence: GPL-3.0-or-later.

## Status: a skeleton, not a product

What exists and was run (`python3 -m unittest discover -s tests`: 24 tests pass; `python3 -m sunshine_care lint --dir fixes.d` is clean):

| Part | What it does |
| --- | --- |
| `events.py` | emits the NDJSON event stream with a monotonic clock |
| `registry.py` | loads fix definitions (`fixes.d/*.toml`), lints them, orders them for a plan |
| `ladder.py` | runs a fix as an ordered ladder of strategies (`strategy`, `alt-source`, `escalation`, `manual`, `external`) and verifies the result; `unverified` is reported as such, never as fixed |
| `primitives.py` | registry of primitives; `module:name` strategies are resolved through the module's `care_rung`, and verification through its `care_check_runner` |
| `present.py`, `vocab.py` | human output through the UX library of Sunshine OS (`care_ui`, from `sunshine-base`), with a plain fallback when it is missing |
| `cli.py` | `sunshine-care lint` and `sunshine-care fix --id ID [--dry-run] [--yes] [--events\|--json]` |

What does **not** exist yet: the verbs `status`, `check`, `plan`, `update`, `verify` and `history`; the check registry; the primitives for packages, boot, filesystem, units and snapshots (only `fixes.d/example-demo.toml`, a template, ships); `sunshine-selfheal`, the bootstrap, hooks and timers; the unix socket for the GUI and the notifier. The engine is not packaged and is not on the Sunshine OS ISO: no installed system has a `sunshine-care` command yet. Today's `sunshine-update`, `sunshine-health` and `sunshine-doctor` are separate tools in the SunshineOS repository; they are to become clients of this engine step by step.

## Where the design lives

In the SunshineOS repository: [FRAMEWORK-SPEC](https://github.com/tak0dan/SunshineOS/blob/main/docs/FRAMEWORK-SPEC.md) (layers, fix registry, event stream, JSON API, migration path; its section 14 keeps the status table), [FRAMEWORK-PARITY](https://github.com/tak0dan/SunshineOS/blob/main/docs/FRAMEWORK-PARITY.md) (comparison with other systems, from public documentation, not behaviour-tested), [FIRST-AID](https://github.com/tak0dan/SunshineOS/blob/main/docs/FIRST-AID.md), [CARE-UX](https://github.com/tak0dan/SunshineOS/blob/main/docs/CARE-UX.md) and [tools-style](https://github.com/tak0dan/SunshineOS/blob/main/docs/tools-style.md).

## Try it

```sh
git clone https://github.com/tak0dan/sunshine-care && cd sunshine-care
python3 -m unittest discover -s tests          # 24 tests
python3 -m sunshine_care lint --dir fixes.d    # prints nothing when the registry is clean
python3 -m sunshine_care fix --id example-demo --dir fixes.d --dry-run
```

A fix is a TOML file in `fixes.d/` (copy `example-demo.toml`): the ids of the checks it repairs, a risk level, and an ordered list of strategies, the last one `manual` (exact commands for a person). Pull requests follow the policy of [tak0dan/.github](https://github.com/tak0dan/.github).
