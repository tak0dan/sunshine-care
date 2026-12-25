[English](README.md) · [Українська](README.uk.md) · [Español](README.es.md) · [Français](README.fr.md)

# sunshine-care

El motor y la puerta de entrada del **marco de cuidado del sistema** de Sunshine OS: actualización, comprobaciones de salud, reparación, autorreparación, hooks y puntos de restauración detrás de un solo comando, `sunshine-care`. Licencia: GPL-3.0-or-later.

## Estado: versión 0.1.0, un motor pequeño y una puerta de entrada

Comprobado ejecutando: `python3 -m unittest discover -s tests` (30 pruebas superadas), `python3 -m sunshine_care lint --dir fixes.d` (sin avisos), `sh bin/sunshine-care self-test` y `status` con `SUNSHINE_CARE_LIB` apuntando a una copia del repositorio.

**Qué existe**

| Parte | Qué hace |
| --- | --- |
| `bin/sunshine-care` | la puerta de entrada: arranca el motor; si python o los archivos del motor están dañados, pide primero a `sunshine-selfheal`, luego imprime los comandos exactos de recuperación y sale con 4 en lugar de un traceback |
| `router.py` | enruta `check`, `update`, `restore` (`restore-points`) y `selfheal` a `sunshine-health`, `sunshine-update`, `sunshine-snapshot` y `sunshine-selfheal`; `status` lee el último resultado en caché con una sola lectura de archivo; `report` muestra la comprobación de salud sin datos personales; `self-test` lista qué ayudantes hay (salida 4 si falta uno obligatorio) |
| `events.py`, `registry.py`, `ladder.py` | el flujo de eventos NDJSON; el registro de reparaciones (`fixes.d/*.toml`) con lint; una reparación como escalera ordenada de estrategias (`strategy`, `alt-source`, `escalation`, `manual`, `external`) con verificación: un escalón que no se verificó se informa `unverified`, nunca como reparado |
| `primitives.py` | las estrategias `module:name` se resuelven mediante el `care_rung` del módulo y la verificación mediante su `care_check_runner` (`sunshine-health` 2.1.0 aporta `care_rung`) |
| `present.py`, `vocab.py` | salida para personas mediante la biblioteca de UX de cuidado de Sunshine OS (`care_ui`, de `sunshine-base`), con una salida simple de respaldo si falta |
| `cli.py` | `lint` y `fix --id ID [--dry-run] [--yes] [--events\|--json]` |

**Qué no existe**: el motor no ejecuta por sí mismo las comprobaciones de salud (`sunshine-care check` cede a `sunshine-health`, `update` a `sunshine-update`); no hay verbos del motor `plan`, `verify` ni `history`; el registro de primitivas está vacío y `fixes.d/` solo incluye una plantilla (`example-demo.toml`), porque las escaleras de reparación reales viven en `sunshine-health`; no hay socket unix para una GUI o un notificador. El PKGBUILD (`pkgs/sunshine-care` en el repositorio SunshineOS) está en main y `sunshine-base` depende de él, y el paquete está publicado en el `repo-2026d` firmado (desde el 2026-12-25), así que un sistema instalado recibe el comando `sunshine-care` con `sunshine-update`; la ISO 13.4.8.1.18 no lo incluye. Las herramientas de cuidado de alrededor (`sunshine-selfheal`, hooks y temporizadores, pruebas de inyección de fallos) están en el repositorio SunshineOS, no aquí.

## Dónde está el diseño

En el repositorio SunshineOS: [FRAMEWORK-SPEC](https://github.com/tak0dan/SunshineOS/blob/main/docs/FRAMEWORK-SPEC.md) (capas, registro de reparaciones, flujo de eventos, API JSON, ruta de migración), [FRAMEWORK-AUTOMATION](https://github.com/tak0dan/SunshineOS/blob/main/docs/FRAMEWORK-AUTOMATION.md) (selfheal, bootstrap, hooks), [FRAMEWORK-PARITY](https://github.com/tak0dan/SunshineOS/blob/main/docs/FRAMEWORK-PARITY.md) (comparación con otros sistemas a partir de documentación pública, sin pruebas de comportamiento), [FIRST-AID](https://github.com/tak0dan/SunshineOS/blob/main/docs/es/FIRST-AID.md), [CARE-UX](https://github.com/tak0dan/SunshineOS/blob/main/docs/CARE-UX.md) y [tools-style](https://github.com/tak0dan/SunshineOS/blob/main/docs/tools-style.md).

## Probarlo

```sh
git clone https://github.com/tak0dan/sunshine-care && cd sunshine-care
python3 -m unittest discover -s tests
python3 -m sunshine_care lint --dir fixes.d                      # no imprime nada si el registro está limpio
python3 -m sunshine_care fix --id example-demo --dir fixes.d --dry-run
```

Una reparación es un archivo TOML en `fixes.d/` (copia `example-demo.toml`): los ids de las comprobaciones que repara, un nivel de riesgo y una lista ordenada de estrategias, la última `manual` (comandos exactos para una persona). Los pull requests siguen la política de [tak0dan/.github](https://github.com/tak0dan/.github).
