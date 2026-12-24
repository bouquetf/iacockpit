# Tâche #004 - Story #057 : Lier la classification au contenu contrôlé

## Objectif
Empêcher une régression masquée entre deux lectures (C2 et C3).

## Contexte
- [Story 057](../story.md), [fiche B03](../validation/20261224-021250-b10e1de/B03.md), [audit](../validation/20261224-021250-b10e1de/index.md) sur b10e1de avec changements locaux.
- Constats : B03
- Dépend de : Aucune
- Nécessaire pour : Tâche #005
- Priorité : P1
- Responsable : fix_outillage
- Relecteur : qa_robustesse
- [Conception](../conception.md), [contrôles](../qualite.md) et [protocole](../non-fonctionnel.md).

## Prompt
Appliquer AGENTS.md et CONTRIBUTING.md. JDK 25, code, commentaires, tests et messages de commit en anglais. Intervenir uniquement sur mandat explicite, sans commit, publication ni service partagé. Préserver les changements étrangers et les historiques.

Reproduire le faux succès sur données isolées. Lier jeton initial, clé de cache et classification aux mêmes octets. Vérifier de nouveau les entrées et le snapshot avant toute transition. Préserver les attentes partielles et le contrat de comparaison de 056.

### Fichiers concernés
| Fichier | Action | Description |
| --- | --- | --- |
| `tools/validation_summary.py` | Modifier | Cohérence des lectures |
| `tools/test_validation_summary.py` | Modifier | Couvrir la régression dans le même incrément |

### Signatures / Structures
Adapter `report_token(target, pairs)`, `FrozenReport` et `compare(paths, snapshot, old, new, moves, full, counts)` ensemble. Préserver `summarize(target, pairs, *, full=False, waiting=None)`, le JSON v1 et `promotion=False`.

### Tests à implémenter
Dans `SummaryTest`, simuler snapshot et renommages stables et les écritures. Garder la vraie classification. Avec une référence vide, servir au candidat une erreur, une lecture saine puis la même erreur. Reproduire le `pass` initial en mode complet. En modes normal et complet, couvrir ce retour au contenu initial et une modification persistante sans imposer trois lectures à la solution. Interdire `pass` et `resume` sur incohérence. Exiger `regression` sur erreur stable, `pass` sur paire saine stable, une classification évitée au rejeu exact et zéro divergence avec le mode complet sur entrées stables.

### Critère de fin - tests verts
Depuis la racine, exiger un code 0 pour chaque commande sous Python 3.13.

- `python -B -m unittest discover -s tools -p test_validation_summary.py`
- `python -B tools/workflow.py --story 057`
- `python -B -m unittest discover -s tools`
- `python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts`

Aucune régression, aucun test supprimé ou désactivé. Seul le coordinateur renomme en task-004-done.md après validation des critères et relecture indépendante.

### Documentation
Consigner dans le reçu la révision, les empreintes, versions, contrôles, commandes, codes, résultats et limites sans secret, chemin personnel ni rapport brut. Transmettre à story-docs le résultat technique et ses limites pour le guide workflow. Aucun changement fonctionnel ou HTTP.
