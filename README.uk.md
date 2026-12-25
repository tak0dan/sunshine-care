[English](README.md) · [Українська](README.uk.md) · [Español](README.es.md) · [Français](README.fr.md)

# sunshine-care

Рушій і «вхідні двері» **каркаса догляду за системою** Sunshine OS: оновлення, перевірка стану, ремонт, самовідновлення, гачки й точки відновлення за однією командою, `sunshine-care`. Ліцензія: GPL-3.0-or-later.

## Стан: версія 0.1.0, малий рушій і вхідні двері

Перевірено запуском: `python3 -m unittest discover -s tests` (30 тестів проходять), `python3 -m sunshine_care lint --dir fixes.d` (без зауважень), `sh bin/sunshine-care self-test` і `status` із `SUNSHINE_CARE_LIB` на копію репозиторію.

**Що є**

| Частина | Що робить |
| --- | --- |
| `bin/sunshine-care` | вхідні двері: запускає рушій; якщо python або файли рушія пошкоджено, спершу кличе `sunshine-selfheal`, потім друкує точні команди відновлення й завершується з кодом 4 замість трасування |
| `router.py` | спрямовує `check`, `update`, `restore` (`restore-points`) і `selfheal` до `sunshine-health`, `sunshine-update`, `sunshine-snapshot` і `sunshine-selfheal`; `status` читає кешований останній результат одним читанням файлу; `report` показує перевірку стану без персональних даних; `self-test` перелічує наявні помічники (код 4, якщо потрібного немає) |
| `events.py`, `registry.py`, `ladder.py` | потік подій NDJSON; реєстр виправлень (`fixes.d/*.toml`) із перевіркою; виправлення як упорядкована драбина стратегій (`strategy`, `alt-source`, `escalation`, `manual`, `external`) із верифікацією: щабель без підтвердження позначається `unverified`, ніколи як виправлено |
| `primitives.py` | стратегії `module:name` розв'язуються через `care_rung` модуля, верифікація — через його `care_check_runner` (`care_rung` надає `sunshine-health` 2.1.0) |
| `present.py`, `vocab.py` | текст для людини через бібліотеку UX догляду Sunshine OS (`care_ui` із `sunshine-base`), із простим запасним виводом, якщо її немає |
| `cli.py` | `lint` і `fix --id ID [--dry-run] [--yes] [--events\|--json]` |

**Чого немає**: рушій сам не виконує перевірки стану (`sunshine-care check` передає керування `sunshine-health`, `update` — `sunshine-update`); немає команд рушія `plan`, `verify`, `history`; реєстр примітивів порожній, а `fixes.d/` містить лише шаблон (`example-demo.toml`), бо справжні драбини ремонту живуть у `sunshine-health`; немає unix-сокета для GUI чи сповіщувача. PKGBUILD (`pkgs/sunshine-care` у репозиторії SunshineOS) є в main, і `sunshine-base` від нього залежить, а пакет опубліковано в підписаному `repo-2026d` (з 2026-12-25), тож встановлена система отримує команду `sunshine-care` через `sunshine-update`; ISO 13.4.8.1.18 її не містить. Супутні інструменти (`sunshine-selfheal`, гачки й таймери, тести з ін'єкцією збоїв) лежать у репозиторії SunshineOS, а не тут.

## Де задум

У репозиторії SunshineOS: [FRAMEWORK-SPEC](https://github.com/tak0dan/SunshineOS/blob/main/docs/FRAMEWORK-SPEC.md) (шари, реєстр виправлень, потік подій, JSON API, шлях міграції), [FRAMEWORK-AUTOMATION](https://github.com/tak0dan/SunshineOS/blob/main/docs/FRAMEWORK-AUTOMATION.md) (selfheal, bootstrap, гачки), [FRAMEWORK-PARITY](https://github.com/tak0dan/SunshineOS/blob/main/docs/FRAMEWORK-PARITY.md) (порівняння з іншими системами за публічною документацією, без перевірки поведінки), [FIRST-AID](https://github.com/tak0dan/SunshineOS/blob/main/docs/FIRST-AID.uk.md), [CARE-UX](https://github.com/tak0dan/SunshineOS/blob/main/docs/CARE-UX.md) і [tools-style](https://github.com/tak0dan/SunshineOS/blob/main/docs/tools-style.md).

## Спробувати

```sh
git clone https://github.com/tak0dan/sunshine-care && cd sunshine-care
python3 -m unittest discover -s tests
python3 -m sunshine_care lint --dir fixes.d                      # нічого не виводить, коли реєстр чистий
python3 -m sunshine_care fix --id example-demo --dir fixes.d --dry-run
```

Виправлення — це файл TOML у `fixes.d/` (скопіюйте `example-demo.toml`): ідентифікатори перевірок, які воно виправляє, рівень ризику й упорядкований список стратегій, остання — `manual` (точні команди для людини). Pull request-и дотримуються політики [tak0dan/.github](https://github.com/tak0dan/.github).
