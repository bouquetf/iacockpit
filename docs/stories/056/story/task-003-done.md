# Tâche #003 - Story #056 : Refuser une politique dupliquée

## Objectif
Interdire la reprise ou le bilan sur un plan dont la politique est équivoque.

## Contexte
- [Story #056](../story.md), C4, [fiche B02](../validation/20261223-183414-524a1db/B02.md) sur 524a1db local
- Constats : B02
- Priorité : P1
- Responsable : story_realisation
- Relecteur : qa_regression
- Dépend de : Aucune
- Nécessaire pour : Tâche #004
- Suivre la [conception](../conception.md), la [qualité](../qualite.md) et les [exigences](../non-fonctionnel.md).

## Prompt
Lire AGENTS.md et CONTRIBUTING.md. Respecter JDK 25 pour Gradle, compilation et inspections. Code, commentaires, tests, exemples de code et messages de commit en anglais. Conserver les libellés existants. Aucun commit ni publication. Préserver les historiques et la tâche 001.

Reproduire la dernière valeur gagnante avec une copie temporaire du plan 001. Partager la lecture du plan entre `debut` en reprise et `bilan`. Détecter les doublons avant conversion en dictionnaire, avant toute écriture ou décision. Conserver la politique des nouveaux cycles et les archives.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| `.agents/skills/story-loop-fr/scripts/cycle.py` | Modifier | Centraliser les deux lectures de plan |
| `.agents/skills/story-loop-fr/scripts/test_cycle.py` | Compléter | Contrôler les deux actions en isolation |

### Signatures / Structures
Préserver `read(path)` en UTF-8 avec BOM accepté et `diagnostics_policy(plan)`. Utiliser `json.loads` avec `object_pairs_hook` sur le modèle de `unique_object` dans `tools/diagnostics.py`. Lever `ValueError` sur répétition de `diagnosticsPolicy` avant `save(path, data)`.

### Tests à implémenter
Dans les fixtures temporaires de `test_unknown_policy_prevents_go_and_resume`, injecter du JSON textuel avec future puis strict, future puis regressions-v1, strict puis regressions-v1, leurs inverses et deux valeurs identiques. Pour chaque action, même avec audit GO, exiger un refus sans REPRISE ni RENDRE, aucun appel à save et aucun fichier altéré. Refuser aussi une valeur inconnue seule. Accepter une valeur valide unique, conserver strict sans champ et regressions-v1 au prochain cycle.

### Critère de fin - tests verts (obligatoire)
Livrer code et tests ensemble. Restituer les résultats avant et après. Depuis la racine, exécuter les contrôles suivants.

- `python -B tools/workflow.py`
- `python -B tools/workflow.py --missions docs/stories/056/cycles/001/missions.json`
- `python -B -m unittest discover -s tools`
- `python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts`

Exiger les codes 0 et trois passages consécutifs des suites hors réseau sur données synthétiques, sans erreur de classement, fuite, régression ni test désactivé ou supprimé. Relever version Python et durées sans seuil. Réserver le contrôle JetBrains final à la tâche #004. Après validation des critères et relecture indépendante uniquement, faire renommer par le coordinateur en `task-003-done.md`. Une nouvelle validation indépendante de la story reste requise.

### Documentation
Restituer en français le refus des politiques multiples et la compatibilité des plans historiques pour le guide `docs/guides/workflow.md`. Transmettre les limites à story-docs en cas de livraison validée. Aucun changement fonctionnel à publier ici.


Aucun contrat HTTP concerné.
