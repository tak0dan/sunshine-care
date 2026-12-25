[English](README.md) · [Українська](README.uk.md) · [Español](README.es.md) · [Français](README.fr.md)

# sunshine-care

The engine and front door of the **care framework** of Sunshine OS: updating, health checks, repair, self-repair, hooks and restore points behind one command, `sunshine-care`. Licence: GPL-3.0-or-later.

## Status: version 0.1.0, a small engine and a front door

Checked by running: `python3 -m unittest discover -s tests` (30 tests pass), `python3 -m sunshine_care lint --dir fixes.d` (clean), `sh bin/sunshine-care self-test` and `status` with `SUNSHINE_CARE_LIB` set to a checkout.

**What exists**

| Part | What it does |
| --- | --- |
| `bin/sunshine-care` | the front door: starts the engine; if python or the engine files are damaged it asks `sunshine-selfheal` first, then prints the exact recovery commands and exits 4 instead of a traceback |
| `router.py` | routes `check`, `update`, `restore` (`restore-points`) and `selfheal` to `sunshine-health`, `sunshine-update`, `sunshine-snapshot` and `sunshine-selfheal`; `status` reads the cached last result in one file read; `report` renders the health check without personal data; `self-test` lists which helpers are present (exit 4 when a required one is missing) |
| `events.py`, `registry.py`, `ladder.py` | the NDJSON event stream; the fix registry (`fixes.d/*.toml`) with lint; a fix as an ordered ladder of strategies (`strategy`, `alt-source`, `escalation`, `manual`, `external`) with verification: a rung that did not verify is reported `unverified`, never as fixed |
| `primitives.py` | `module:name` strategies are resolved through the module's `care_rung`, verification through its `care_check_runner` (`sunshine-health` 2.1.0 provides `care_rung`) |
| `present.py`, `vocab.py` | human output through the care UX library of Sunshine OS (`care_ui`, from `sunshine-base`), with a plain fallback when it is missing |
| `cli.py` | `lint` and `fix --id ID [--dry-run] [--yes] [--events\|--json]` |

**What does not exist**: the engine does not run the health checks itself (`sunshine-care check` hands over to `sunshine-health`, `update` to `sunshine-update`); there are no engine verbs `plan`, `verify` or `history`; the primitives registry is empty and `fixes.d/` ships only a template (`example-demo.toml`), because the real repair ladders live in `sunshine-health`; there is no unix socket for a GUI or notifier. The PKGBUILD (`pkgs/sunshine-care` in the SunshineOS repository) is in main, and `sunshine-base` depends on it, and the package is published in the signed `repo-2026d` (since 2026-12-25), so an installed system gets the `sunshine-care` command with `sunshine-update`; the 13.4.8.1.18 ISO does not carry it. The care tools around it (`sunshine-selfheal`, hooks and timers, fault-injection tests) are in the SunshineOS repository, not here.

## Where the design lives

In the SunshineOS repository: [FRAMEWORK-SPEC](https://github.com/tak0dan/SunshineOS/blob/main/docs/FRAMEWORK-SPEC.md) (layers, fix registry, event stream, JSON API, migration path), [FRAMEWORK-AUTOMATION](https://github.com/tak0dan/SunshineOS/blob/main/docs/FRAMEWORK-AUTOMATION.md) (selfheal, bootstrap, hooks), [FRAMEWORK-PARITY](https://github.com/tak0dan/SunshineOS/blob/main/docs/FRAMEWORK-PARITY.md) (comparison with other systems from public documentation, not behaviour-tested), [FIRST-AID](https://github.com/tak0dan/SunshineOS/blob/main/docs/FIRST-AID.md), [CARE-UX](https://github.com/tak0dan/SunshineOS/blob/main/docs/CARE-UX.md) and [tools-style](https://github.com/tak0dan/SunshineOS/blob/main/docs/tools-style.md).

## Try it

```sh
git clone https://github.com/tak0dan/sunshine-care && cd sunshine-care
python3 -m unittest discover -s tests
python3 -m sunshine_care lint --dir fixes.d                      # prints nothing when the registry is clean
python3 -m sunshine_care fix --id example-demo --dir fixes.d --dry-run
```

A fix is a TOML file in `fixes.d/` (copy `example-demo.toml`): the ids of the checks it repairs, a risk level and an ordered list of strategies, the last one `manual` (exact commands for a person). Pull requests follow the policy of [tak0dan/.github](https://github.com/tak0dan/.github).
