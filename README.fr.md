[English](README.md) · [Українська](README.uk.md) · [Español](README.es.md) · [Français](README.fr.md)

# sunshine-care

Le moteur du **cadre de soin du système** de Sunshine OS : mises à jour, contrôles de santé, réparation, auto-réparation, hooks et points de restauration derrière une seule porte, `sunshine-care`. Licence : GPL-3.0-or-later.

## État : un squelette, pas un produit

Ce qui existe et a été exécuté (`python3 -m unittest discover -s tests` : 24 tests réussis ; `python3 -m sunshine_care lint --dir fixes.d` sans avertissement) :

| Partie | Ce qu’elle fait |
| --- | --- |
| `events.py` | émet le flux d’événements NDJSON avec une horloge monotone |
| `registry.py` | charge les définitions de réparations (`fixes.d/*.toml`), les valide et les ordonne pour un plan |
| `ladder.py` | exécute une réparation comme une échelle ordonnée de stratégies (`strategy`, `alt-source`, `escalation`, `manual`, `external`) et vérifie le résultat ; `unverified` est signalé tel quel, jamais comme réparé |
| `primitives.py` | registre de primitives ; les stratégies `module:name` sont résolues par le `care_rung` du module et la vérification par son `care_check_runner` |
| `present.py`, `vocab.py` | sortie pour les humains via la bibliothèque UX de Sunshine OS (`care_ui`, de `sunshine-base`), avec une sortie simple de repli si elle manque |
| `cli.py` | `sunshine-care lint` et `sunshine-care fix --id ID [--dry-run] [--yes] [--events\|--json]` |

Ce qui **n’existe pas encore** : les verbes `status`, `check`, `plan`, `update`, `verify` et `history` ; le registre de contrôles ; les primitives pour les paquets, le démarrage, le système de fichiers, les unités et les instantanés (seul `fixes.d/example-demo.toml`, un modèle, est fourni) ; `sunshine-selfheal`, le bootstrap, les hooks et les minuteurs ; le socket unix pour l’interface graphique et le notificateur. Le moteur n’est ni empaqueté ni sur l’ISO de Sunshine OS : aucun système installé n’a encore de commande `sunshine-care`. `sunshine-update`, `sunshine-health` et `sunshine-doctor` d’aujourd’hui sont des outils séparés du dépôt SunshineOS ; ils deviendront des clients de ce moteur pas à pas.

## Où se trouve la conception

Dans le dépôt SunshineOS : [FRAMEWORK-SPEC](https://github.com/tak0dan/SunshineOS/blob/main/docs/FRAMEWORK-SPEC.md) (couches, registre de réparations, flux d’événements, API JSON, chemin de migration ; sa section 14 tient le tableau d’état), [FRAMEWORK-PARITY](https://github.com/tak0dan/SunshineOS/blob/main/docs/FRAMEWORK-PARITY.md) (comparaison avec d’autres systèmes d’après la documentation publique, sans test de comportement), [FIRST-AID](https://github.com/tak0dan/SunshineOS/blob/main/docs/fr/FIRST-AID.md), [CARE-UX](https://github.com/tak0dan/SunshineOS/blob/main/docs/CARE-UX.md) et [tools-style](https://github.com/tak0dan/SunshineOS/blob/main/docs/tools-style.md).

## L’essayer

```sh
git clone https://github.com/tak0dan/sunshine-care && cd sunshine-care
python3 -m unittest discover -s tests          # 24 tests
python3 -m sunshine_care lint --dir fixes.d    # n’affiche rien quand le registre est propre
python3 -m sunshine_care fix --id example-demo --dir fixes.d --dry-run
```

Une réparation est un fichier TOML dans `fixes.d/` (copiez `example-demo.toml`) : les identifiants des contrôles qu’elle répare, un niveau de risque et une liste ordonnée de stratégies, la dernière étant `manual` (commandes exactes pour une personne). Les pull requests suivent la politique de [tak0dan/.github](https://github.com/tak0dan/.github).
