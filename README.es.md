[English](README.md) · [Українська](README.uk.md) · [Español](README.es.md) · [Français](README.fr.md)

# sunshine-care

El motor del **marco de cuidado del sistema** de Sunshine OS: actualización, comprobaciones de salud, reparación, autorreparación, hooks y puntos de restauración detrás de una sola puerta, `sunshine-care`. Licencia: GPL-3.0-or-later.

## Estado: un esqueleto, no un producto

Lo que existe y se ejecutó (`python3 -m unittest discover -s tests`: 24 pruebas superadas; `python3 -m sunshine_care lint --dir fixes.d` sin avisos):

| Parte | Qué hace |
| --- | --- |
| `events.py` | emite el flujo de eventos NDJSON con un reloj monótono |
| `registry.py` | carga las definiciones de reparaciones (`fixes.d/*.toml`), las valida y las ordena para un plan |
| `ladder.py` | ejecuta una reparación como una escalera ordenada de estrategias (`strategy`, `alt-source`, `escalation`, `manual`, `external`) y verifica el resultado; `unverified` se informa como tal, nunca como reparado |
| `primitives.py` | registro de primitivas; las estrategias `module:name` se resuelven mediante el `care_rung` del módulo y la verificación mediante su `care_check_runner` |
| `present.py`, `vocab.py` | salida para personas mediante la biblioteca de UX de Sunshine OS (`care_ui`, de `sunshine-base`), con una salida simple de respaldo si falta |
| `cli.py` | `sunshine-care lint` y `sunshine-care fix --id ID [--dry-run] [--yes] [--events\|--json]` |

Lo que **aún no existe**: los verbos `status`, `check`, `plan`, `update`, `verify` e `history`; el registro de comprobaciones; las primitivas de paquetes, arranque, sistema de archivos, unidades e instantáneas (solo se incluye `fixes.d/example-demo.toml`, una plantilla); `sunshine-selfheal`, el bootstrap, los hooks y los temporizadores; el socket unix para la GUI y el notificador. El motor no está empaquetado ni en la ISO de Sunshine OS: ningún sistema instalado tiene todavía un comando `sunshine-care`. `sunshine-update`, `sunshine-health` y `sunshine-doctor` de hoy son herramientas separadas del repositorio SunshineOS; irán pasando a ser clientes de este motor paso a paso.

## Dónde está el diseño

En el repositorio SunshineOS: [FRAMEWORK-SPEC](https://github.com/tak0dan/SunshineOS/blob/main/docs/FRAMEWORK-SPEC.md) (capas, registro de reparaciones, flujo de eventos, API JSON, ruta de migración; su sección 14 guarda la tabla de estado), [FRAMEWORK-PARITY](https://github.com/tak0dan/SunshineOS/blob/main/docs/FRAMEWORK-PARITY.md) (comparación con otros sistemas a partir de documentación pública, sin pruebas de comportamiento), [FIRST-AID](https://github.com/tak0dan/SunshineOS/blob/main/docs/es/FIRST-AID.md), [CARE-UX](https://github.com/tak0dan/SunshineOS/blob/main/docs/CARE-UX.md) y [tools-style](https://github.com/tak0dan/SunshineOS/blob/main/docs/tools-style.md).

## Probarlo

```sh
git clone https://github.com/tak0dan/sunshine-care && cd sunshine-care
python3 -m unittest discover -s tests          # 24 pruebas
python3 -m sunshine_care lint --dir fixes.d    # no imprime nada si el registro está limpio
python3 -m sunshine_care fix --id example-demo --dir fixes.d --dry-run
```

Una reparación es un archivo TOML en `fixes.d/` (copia `example-demo.toml`): los ids de las comprobaciones que repara, un nivel de riesgo y una lista ordenada de estrategias, la última `manual` (comandos exactos para una persona). Los pull requests siguen la política de [tak0dan/.github](https://github.com/tak0dan/.github).
