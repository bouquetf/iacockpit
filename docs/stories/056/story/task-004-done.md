# Tâche #004 - Story #056 : Vérifier l’export JetBrains fourni

## Objectif
Établir la couverture réelle de la version finale après les deux corrections.

## Contexte
- [Story #056](../story.md), contrôle strict du cycle 001, [fiche B03](../validation/20261223-183414-524a1db/B03.md) sur 524a1db local
- Constats : B03
- Priorité : P0
- Responsable : fix_outillage
- Relecteur : qa_statique
- Dépend de : Tâche #002, Tâche #003
- Suivre la [conception](../conception.md), la [qualité](../qualite.md) et les [exigences](../non-fonctionnel.md).

## Prompt
Lire AGENTS.md et CONTRIBUTING.md. Respecter JDK 25 pour Gradle, compilation et inspections. Code, commentaires, tests, exemples de code et messages de commit en anglais. Conserver les libellés existants. Aucun commit ni publication. Préserver les historiques et la tâche 001.

Examiner uniquement l’export Inspect Code fourni par le responsable du runner selon la [grille](../../../../.agents/skills/validation-workflow-fr/references/qualite.md). Ne lancer ni contacter aucun IDE, ne modifier ni poste, ni projet, ni produit. Les quatre réponses vides de [la collecte antérieure](../cycles/001/inspection.md) ne prouvent pas la couverture. Sans export valide, maintenir la pause et le NO GO sans relance automatique.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| `tools/diagnostics.py`, `tools/test_diagnostics.py` | Lire | Comparer les empreintes finales |
| `.agents/skills/story-loop-fr/scripts/cycle.py`, `.agents/skills/story-loop-fr/scripts/test_cycle.py` | Lire | Vérifier les deux autres fichiers |
| `.idea/inspectionProfiles/Project_Default.xml` | Lire | Vérifier le profil actif attesté |

### Signatures / Structures
Rapprocher racine du worktree 056, révision et contenu local, versions IDE et plugins requis, SDK 25, profil, indexation achevée, analyse terminée et liste des fichiers effectivement inspectés. Comparer les SHA-256 du runner avant et après inspection à ceux du disque. Lire les problèmes XML et compter par fichier les erreurs, avertissements et alertes faibles.

### Tests à implémenter
Aucun test à écrire. Valider la preuve seulement si complète, actuelle et attribuable. Rejeter tout export vide non attesté, périmé, partiel ou limité aux erreurs. Faire examiner toute sévérité inconnue. En mode strict, tout diagnostic même ancien impose NO GO et traitement distinct suivi d’une nouvelle preuve.

### Critère de fin - tests verts (obligatoire)
Depuis la racine, comparer aux empreintes attestées avec `Get-FileHash -Algorithm SHA256 -LiteralPath tools/diagnostics.py,tools/test_diagnostics.py,.agents/skills/story-loop-fr/scripts/cycle.py,.agents/skills/story-loop-fr/scripts/test_cycle.py`. Exiger quatre concordances et zéro diagnostic strict. Vérifier sur les reçus de la version finale les commandes suivantes sans les relancer.

- `python -B tools/workflow.py`
- `python -B tools/workflow.py --missions docs/stories/056/cycles/001/missions.json`
- `python -B -m unittest discover -s tools`
- `python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts`

Exiger les codes 0 et trois passages consécutifs des suites hors réseau sur données synthétiques, sans erreur de classement, fuite, régression ni test désactivé ou supprimé. Relever version Python et durées sans seuil. Maintenir la pause en cas de preuve insuffisante. Après validation des critères et relecture indépendante uniquement, faire renommer par le coordinateur en `task-004-done.md`. Une nouvelle validation indépendante de la story reste requise.

### Documentation
Restituer en français la couverture, les compteurs, les métadonnées et les limites de l’export fourni pour le guide `docs/guides/workflow.md`. Transmettre les limites à story-docs en cas de livraison validée. Aucun changement fonctionnel à publier ici.


Aucun contrat HTTP concerné.
