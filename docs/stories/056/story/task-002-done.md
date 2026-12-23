# Tâche #002 - Story #056 : Suspendre le classement sur origine ambiguë

## Objectif
Empêcher qu’un choix arbitraire de Git masque une aggravation.

## Contexte
- [Story #056](../story.md), C2 et C3, [fiche B01](../validation/20261223-183414-524a1db/B01.md) sur 524a1db local
- Constats : B01
- Priorité : P0
- Responsable : story_realisation
- Relecteur : qa_regression
- Dépend de : Aucune
- Nécessaire pour : Tâche #004
- Suivre la [conception](../conception.md), la [qualité](../qualite.md) et les [exigences](../non-fonctionnel.md).

## Prompt
Lire AGENTS.md et CONTRIBUTING.md. Respecter JDK 25 pour Gradle, compilation et inspections. Code, commentaires, tests, exemples de code et messages de commit en anglais. Conserver les libellés existants. Aucun commit ni publication. Préserver les historiques et la tâche 001.

Reproduire dans un dépôt temporaire le cas des deux guides identiques supprimés et du guide édité ajouté. Depuis la racine, `git -C docs/stories/056/validation/20261223-183414-524a1db/preuve diff --no-index -M --name-status avant apres` retourne 1 pour différences. Le choix R096 depuis alpha masque la hausse possible depuis beta. Contrôler les origines supprimées avant de valider la correspondance, même pour une destination éditée suivie. Suspendre sans boucle si plusieurs contenus sources identiques permettent des décisions différentes.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| `tools/diagnostics.py` | Modifier | Vérifier les paires Git avant classement |
| `tools/test_diagnostics.py` | Compléter | Couvrir les origines concurrentes et la reprise |

### Signatures / Structures
Conserver `renames(base, old, new)` et sa table source → destination. Utiliser `require` pour signaler le doute à `main()` avant `classify(before, after)`. Préserver `check_unresolved_moves(before, after, old, new, moves)` et les déplacements non suivis.

### Tests à implémenter
À règle, symbole Module et contexte identiques, utiliser alpha warning, beta weak, gamma warning. Inverser les entrées et simuler chaque origine Git. Exiger code 2, `pending`, `recollect-or-review`, aucune catégorie ni donnée brute. Après clarification et nouvelle collecte, vérifier source unique alpha inchangée (0), beta aggravée (1), déplacement exact unique inchangé (0) et doublon faible nouveau (1).

### Critère de fin - tests verts (obligatoire)
Livrer code et tests ensemble. Restituer les résultats avant et après. Depuis la racine, exécuter les contrôles suivants.

- `python -B tools/workflow.py`
- `python -B tools/workflow.py --missions docs/stories/056/cycles/001/missions.json`
- `python -B -m unittest discover -s tools`
- `python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts`

Exiger les codes 0 et trois passages consécutifs des suites hors réseau sur données synthétiques, sans erreur de classement, fuite, régression ni test désactivé ou supprimé. Relever version Python et durées sans seuil. Réserver le contrôle JetBrains final à la tâche #004. Après validation des critères et relecture indépendante uniquement, faire renommer par le coordinateur en `task-002-done.md`. Une nouvelle validation indépendante de la story reste requise.

### Documentation
Restituer en français l’attente pour origine ambiguë et la reprise sur preuve clarifiée pour le guide `docs/guides/workflow.md`. Transmettre les limites à story-docs en cas de livraison validée. Aucun changement fonctionnel à publier ici.


Aucun contrat HTTP concerné.
