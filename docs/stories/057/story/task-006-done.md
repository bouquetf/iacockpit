# Tâche #006 - Story #057 : Comparer les diagnostics JetBrains du candidat final

## Objectif
Obtenir une paire comparable pour C2 et C3 selon `regressions-v1`. Maintenir la pause en l’absence de preuve valide.

## Contexte
- [Story 057](../story.md), [fiche B02](../validation/20261224-021250-b10e1de/B02.md), [audit](../validation/20261224-021250-b10e1de/index.md) sur b10e1de avec changements locaux.
- Constats : B02
- Dépend de : Tâche #005
- Nécessaire pour : Tâche #003
- Priorité : P1
- Responsable : fix_outillage
- Relecteur : qa_statique
- [Conception](../conception.md), [contrôles](../qualite.md) et [protocole](../non-fonctionnel.md).

## Prompt
Appliquer AGENTS.md et CONTRIBUTING.md. JDK 25, code, commentaires, tests et messages de commit en anglais. Intervenir uniquement sur mandat explicite, sans commit, publication ni service partagé. Préserver les changements étrangers et les historiques.

Collecte et revue seules, sans correction ni modification de configuration. Exiger une instance isolée autorisée. Vérifier la racine réellement ciblée, l’indexation complète, les versions IDE et plugins Python, JDK 25 et le profil versionné Project Default. Refuser le projet principal et préserver les XML utilisateur. Suivre le [guide](../../../guides/workflow.md) sur la référence isolée et le candidat final de 057, à périmètre logique identique. Attester les fichiers ajoutés côté candidat et leur absence à la référence.

### Fichiers concernés
| Fichier | Action | Description |
| --- | --- | --- |
| `docs/stories/057/qualite.md` | Lire | Contrôles obligatoires |
| `tools/validation_{metrics,evidence,summary}.py` et `tools/test_validation_{metrics,evidence,summary}.py` | Inspecter uniquement | Trois modules et leurs trois suites |

### Signatures / Structures
Utiliser deux exports JSON UTF-8 hors dépôt avec `revision`, `fingerprint`, métadonnées identiques d’outil, version, profil et périmètre, `complete` attesté et occurrences incluant `weak`, `warning` et `error`. Conserver les originaux privés. Confirmer la référence du cycle `b10e1de`.

### Tests à implémenter
Sans ajouter de test, vérifier la couverture des six fichiers et la fidélité des exports, même sans diagnostic. Une mauvaise racine, une variation d’empreinte, une couverture incertaine ou un profil différent maintiennent le contrôle en attente. Consigner les cinq totaux `new`, `worsened`, `unchanged`, `improved`, `resolved`. Exiger zéro `new` et zéro `worsened` pour un avis favorable. Renvoyer toute régression confirmée au coordinateur, sans correction automatique.

### Critère de fin - tests verts
Depuis la racine, exécuter `python -B tools/diagnostics.py --target b10e1de --snapshot` avant et après collecte. Si les empreintes restent identiques, comparer les exports valides par `python -B tools/diagnostics.py --target b10e1de ../reference.json ../candidate.json`. Exiger des codes 0 et la revue des preuves externes. Les suites locales seules ne suffisent pas.

Depuis la racine, exiger un code 0 pour chaque commande sous Python 3.13.

- `python -B tools/workflow.py --story 057`
- `python -B -m unittest discover -s tools`
- `python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts`

Aucune régression, aucun test supprimé ou désactivé. Seul le coordinateur renomme en task-006-done.md après validation des critères et relecture indépendante.

### Documentation
Consigner dans le reçu la révision, les empreintes, versions, contrôles, commandes, codes, résultats et limites sans secret, chemin personnel ni rapport brut. Transmettre à story-docs le résultat technique et ses limites pour le guide workflow. Aucun changement fonctionnel ou HTTP.
