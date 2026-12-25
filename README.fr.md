[English](README.md) · [Українська](README.uk.md) · [Español](README.es.md) · [Français](README.fr.md)

# sunshine-care

Le moteur et la porte d’entrée du **cadre de soin du système** de Sunshine OS : mises à jour, contrôles de santé, réparation, auto-réparation, hooks et points de restauration derrière une seule commande, `sunshine-care`. Licence : GPL-3.0-or-later.

## État : version 0.1.0, un petit moteur et une porte d’entrée

Vérifié en exécutant : `python3 -m unittest discover -s tests` (30 tests réussis), `python3 -m sunshine_care lint --dir fixes.d` (sans avertissement), `sh bin/sunshine-care self-test` et `status` avec `SUNSHINE_CARE_LIB` pointant vers une copie du dépôt.

**Ce qui existe**

| Partie | Ce qu’elle fait |
| --- | --- |
| `bin/sunshine-care` | la porte d’entrée : démarre le moteur ; si python ou les fichiers du moteur sont abîmés, elle demande d’abord à `sunshine-selfheal`, puis affiche les commandes exactes de récupération et sort avec 4 au lieu d’une trace d’erreur |
| `router.py` | aiguille `check`, `update`, `restore` (`restore-points`) et `selfheal` vers `sunshine-health`, `sunshine-update`, `sunshine-snapshot` et `sunshine-selfheal` ; `status` lit le dernier résultat en cache en une seule lecture de fichier ; `report` présente le contrôle de santé sans données personnelles ; `self-test` liste les assistants présents (sortie 4 s’il en manque un obligatoire) |
| `events.py`, `registry.py`, `ladder.py` | le flux d’événements NDJSON ; le registre de réparations (`fixes.d/*.toml`) avec lint ; une réparation comme échelle ordonnée de stratégies (`strategy`, `alt-source`, `escalation`, `manual`, `external`) avec vérification : un échelon non vérifié est signalé `unverified`, jamais comme réparé |
| `primitives.py` | les stratégies `module:name` sont résolues par le `care_rung` du module et la vérification par son `care_check_runner` (`sunshine-health` 2.1.0 fournit `care_rung`) |
| `present.py`, `vocab.py` | sortie pour les humains via la bibliothèque UX de soin de Sunshine OS (`care_ui`, de `sunshine-base`), avec une sortie simple de repli si elle manque |
| `cli.py` | `lint` et `fix --id ID [--dry-run] [--yes] [--events\|--json]` |

**Ce qui n’existe pas** : le moteur n’exécute pas lui-même les contrôles de santé (`sunshine-care check` passe la main à `sunshine-health`, `update` à `sunshine-update`) ; il n’y a pas de verbes du moteur `plan`, `verify` ni `history` ; le registre de primitives est vide et `fixes.d/` ne contient qu’un modèle (`example-demo.toml`), car les vraies échelles de réparation vivent dans `sunshine-health` ; il n’y a pas de socket unix pour une interface graphique ou un notificateur. Le PKGBUILD (`pkgs/sunshine-care` dans le dépôt SunshineOS) est dans main et `sunshine-base` en dépend, et le paquet est publié dans le `repo-2026d` signé (depuis le 2026-12-25) : un système installé reçoit la commande `sunshine-care` avec `sunshine-update` ; l’ISO 13.4.8.1.18 ne l’inclut pas. Les outils de soin autour (`sunshine-selfheal`, hooks et minuteurs, tests d’injection de pannes) sont dans le dépôt SunshineOS, pas ici.

## Où se trouve la conception

Dans le dépôt SunshineOS : [FRAMEWORK-SPEC](https://github.com/tak0dan/SunshineOS/blob/main/docs/FRAMEWORK-SPEC.md) (couches, registre de réparations, flux d’événements, API JSON, chemin de migration), [FRAMEWORK-AUTOMATION](https://github.com/tak0dan/SunshineOS/blob/main/docs/FRAMEWORK-AUTOMATION.md) (selfheal, bootstrap, hooks), [FRAMEWORK-PARITY](https://github.com/tak0dan/SunshineOS/blob/main/docs/FRAMEWORK-PARITY.md) (comparaison avec d’autres systèmes d’après la documentation publique, sans test de comportement), [FIRST-AID](https://github.com/tak0dan/SunshineOS/blob/main/docs/fr/FIRST-AID.md), [CARE-UX](https://github.com/tak0dan/SunshineOS/blob/main/docs/CARE-UX.md) et [tools-style](https://github.com/tak0dan/SunshineOS/blob/main/docs/tools-style.md).

## L’essayer

```sh
git clone https://github.com/tak0dan/sunshine-care && cd sunshine-care
python3 -m unittest discover -s tests
python3 -m sunshine_care lint --dir fixes.d                      # n’affiche rien quand le registre est propre
python3 -m sunshine_care fix --id example-demo --dir fixes.d --dry-run
```

Une réparation est un fichier TOML dans `fixes.d/` (copiez `example-demo.toml`) : les identifiants des contrôles qu’elle répare, un niveau de risque et une liste ordonnée de stratégies, la dernière étant `manual` (commandes exactes pour une personne). Les pull requests suivent la politique de [tak0dan/.github](https://github.com/tak0dan/.github).
