# Tâche #004 - Story #058 — Vérifier les attentes indépendantes avant réemploi

## Objectif
Refuser la réutilisation d’une preuve dont le rapport ne correspond plus aux fichiers et versions attendus. Conserver le réemploi valide.

## Contexte
- NFR: NFR-C-006 NFR-C-007 NFR-W-008 NFR-Q-009
- [Story 058](../story.md), C4, [B01](../validation/2026-12-27-1338-7fba426/B01.md), [contrat commun](../../contrat-preuves.md).
- Constats : B01
- Dépend de : Tâche #001
- Nécessaire pour : Tâche #003
- Priorité : P1
- Responsable : fix_outillage
- Relecteur : qa_statique

## Prompt
Lire AGENTS.md et CONTRIBUTING.md. Code, commentaires et tests en anglais. JDK 25. Reproduire B01 sur le convertisseur local existant. Séparer les attentes de la demande du rapport contrôlé. Préserver #056 et le format du contrat partagé. Aucun lancement Qodana, hook, accès externe ou changement des prompts existants. Ne pas exécuter simultanément avec 002 sur les mêmes fichiers.

### Fichiers concernés
| Fichier | Action | Description |
| --- | --- | --- |
| tools/qodana_report.py | Modifier | Vérifier les attentes de réemploi |
| tools/test_qodana_report.py | Modifier | Étendre LocalEvidence |
| docs/guides/workflow.md | Modifier | Documenter les données attendues du consommateur |

### Signatures / Structures
Partir de reusable(proof, identity, report). Fournir à cette fonction les attentes indépendantes nécessaires à la vérification des versions et de la liste complète issue de diagnostics.coverage(files, "jetbrains"). Adapter tous les appelants locaux. Refuser les attentes manquantes ou incohérentes en retournant False. Conserver les clés du contrat.

### Tests à implémenter
Depuis le jeu de trois fichiers de LocalEvidence, garder identity constante et recalculer proof.report séparément après réduction de covered à A.java, ajout d’un chemin ou substitution de version. Exiger False dans chaque cas. Confirmer True pour l’original, False pour une preuve partielle ou périmée. Conserver les assertions antérieures.

### Critère de fin - tests verts
Depuis la racine, montrer le défaut avant correction puis exiger le code 0 sans suppression de test.
- `python -B -m unittest tools.test_qodana_report`
- `python -B tools/workflow.py --story 058`
- `python -B -m unittest discover -s tools`
- `python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts`

Relecture indépendante puis renommage en task-004-done.md par le coordinateur après validation uniquement. Cette tâche ne qualifie aucun moteur.

### Documentation
Décrire les attentes indépendantes et le retour en attente dans le guide du workflow. Aucun contrat HTTP concerné.
