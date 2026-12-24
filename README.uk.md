[English](README.md) · [Українська](README.uk.md) · [Español](README.es.md) · [Français](README.fr.md)

# sunshine-care

Рушій **каркаса догляду за системою** Sunshine OS: оновлення, перевірка стану, ремонт, самовідновлення, гачки й точки відновлення за одними дверима, `sunshine-care`. Ліцензія: GPL-3.0-or-later.

## Стан: каркас, а не готовий продукт

Що існує й було запущено (`python3 -m unittest discover -s tests`: 24 тести проходять; `python3 -m sunshine_care lint --dir fixes.d` без зауважень):

| Частина | Що робить |
| --- | --- |
| `events.py` | видає потік подій NDJSON з монотонним годинником |
| `registry.py` | завантажує описи виправлень (`fixes.d/*.toml`), перевіряє їх і впорядковує для плану |
| `ladder.py` | виконує виправлення як упорядковану драбину стратегій (`strategy`, `alt-source`, `escalation`, `manual`, `external`) і перевіряє результат; `unverified` так і повідомляється, ніколи як виправлено |
| `primitives.py` | реєстр примітивів; стратегії `module:name` розв'язуються через `care_rung` модуля, а перевірка — через його `care_check_runner` |
| `present.py`, `vocab.py` | текст для людини через бібліотеку UX Sunshine OS (`care_ui` із `sunshine-base`), з простим запасним виводом, якщо її немає |
| `cli.py` | `sunshine-care lint` і `sunshine-care fix --id ID [--dry-run] [--yes] [--events\|--json]` |

Чого **ще немає**: команд `status`, `check`, `plan`, `update`, `verify`, `history`; реєстру перевірок; примітивів для пакетів, завантаження, файлових систем, юнітів і знімків (постачається лише `fixes.d/example-demo.toml` — шаблон); `sunshine-selfheal`, bootstrap, гачків і таймерів; unix-сокета для GUI і сповіщувача. Рушій не запакований і не входить до ISO Sunshine OS: на встановлених системах команди `sunshine-care` ще немає. Нинішні `sunshine-update`, `sunshine-health` і `sunshine-doctor` — окремі інструменти в репозиторії SunshineOS; вони поступово стануть клієнтами цього рушія.

## Де задум

У репозиторії SunshineOS: [FRAMEWORK-SPEC](https://github.com/tak0dan/SunshineOS/blob/main/docs/FRAMEWORK-SPEC.md) (шари, реєстр виправлень, потік подій, JSON API, шлях міграції; розділ 14 тримає таблицю стану), [FRAMEWORK-PARITY](https://github.com/tak0dan/SunshineOS/blob/main/docs/FRAMEWORK-PARITY.md) (порівняння з іншими системами за публічною документацією, без перевірки поведінки), [FIRST-AID](https://github.com/tak0dan/SunshineOS/blob/main/docs/FIRST-AID.uk.md), [CARE-UX](https://github.com/tak0dan/SunshineOS/blob/main/docs/CARE-UX.md) і [tools-style](https://github.com/tak0dan/SunshineOS/blob/main/docs/tools-style.md).

## Спробувати

```sh
git clone https://github.com/tak0dan/sunshine-care && cd sunshine-care
python3 -m unittest discover -s tests          # 24 тести
python3 -m sunshine_care lint --dir fixes.d    # нічого не виводить, коли реєстр чистий
python3 -m sunshine_care fix --id example-demo --dir fixes.d --dry-run
```

Виправлення — це файл TOML у `fixes.d/` (скопіюйте `example-demo.toml`): ідентифікатори перевірок, які воно виправляє, рівень ризику й упорядкований список стратегій, остання — `manual` (точні команди для людини). Pull request-и дотримуються політики [tak0dan/.github](https://github.com/tak0dan/.github).
