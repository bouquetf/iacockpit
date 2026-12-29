# Tâche #006 - Story #063 : Mesurer la couverture web du témoin Jenkins

## Objectif
Identifier où la mesure disparaît sur le témoin positif et corriger la collecte ou sa transmission à la première frontière fautive. Conserver l’indication d’indisponibilité pour une mesure réellement absente.

## Contexte
- NFR: NFR-Q-009 NFR-R-004 NFR-C-006 NFR-C-007
- [Story 063](../story.md), C4 et C6, [fiche B04](../validation/2026-12-27-2339-0178e43/B04.md), [conception](../conception.md), [qualification](../qualite.md)
- Constats : B04
- Dépend de : Aucune
- Responsable : story_realisation
- Relecteur : qa_regression
- Priorité : P0

## Prompt
Lire AGENTS.md et CONTRIBUTING.md. Sous JDK 25, écrire code, commentaires, tests et messages de commit en anglais. Aucun commit ni publication. Agir sur mandat distinct. La tâche 001 conserve la responsabilité globale et la tâche 005 la qualification des parcours. Ne pas modifier leurs prompts. Lors de l’essai sur 0178e43 + révision locale 11, le premier manifeste réussit, Java affiche 60,05 % et Web coverage est indisponible. Le [reçu](../cycles/002/task-005.md) décrit une sonde Windows distincte. Ne pas déduire du seul filtrage des URL une cause Linux.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| ci/runner/step.sh:45, ci/runner/collect.cjs:54-78 | Caractériser et corriger si confirmé | Production V8 des workers, lecture bornée et sélection des fonctions applicatives |
| ci/report.py:162-184 | Vérifier le contrat | Préserver le calcul et corriger seulement une perte démontrée |
| ci/test_report.py et ci/test_build.py:513-516 | Tester | Ajouter la régression ciblée et conserver l’assertion réelle |

### Signatures / Structures
Suivre NODE_V8_COVERAGE, web(), collect(stage, runner, guard, bounded, details) puis parse_documents(stage, data, expected). Le champ coverage contient une paire de compteurs entiers [exécutées, total] ou une absence. Conserver l’identité de tentative, les plafonds de ressources, les refus de liens et la séparation du manifeste #027. Produire uniquement des compteurs expurgés. Ne pas archiver les scripts V8 ni le HTML brut.

### Tests à implémenter
Sur un témoin synthétique et dans le runner isolé, départager absence de données des workers, filtre des modules, limites de lecture et projection. Reproduire d’abord la perte. Vérifier la mesure de fonctions connues, le dédoublonnage entre workers et l’exclusion des dépendances. Vérifier 0 % sur un total positif, indisponibilité sur total nul ou entrée illisible et conservation des résultats JUnit. Si le défaut a disparu, restituer la preuve sans changement inutile. Exiger une valeur issue des données réelles dans BuildTests.test_build_checks_history.

### Critère de fin - tests verts (obligatoire)
Depuis la racine sous JDK 25, lancer `node --check ci/runner/collect.cjs`, `python -B -m unittest discover -s ci -t . -p "test*report*.py"` et `python -B tools/workflow.py --story 063`. Après revue et réservation par le coordinateur d’une pile Jenkins jetable du projet avec plages et images vérifiées, lancer `python -B -m unittest ci.test_build.BuildTests.test_build_checks_history`. Mutualiser cette preuve avec 005 sur la même révision. Exiger les codes 0 sans affaiblir d’assertion, conserver le rouge puis le vert avec empreintes et durées. Signaler toute autre rupture au coordinateur. Aucun service personnel. Renommage en task-006-done.md réservé au coordinateur après validation et revue favorable.

### Documentation
Transmettre à story-docs la définition de la mesure et la distinction entre zéro et absence pour le guide du workflow en français après validation. Aucun changement de documentation fonctionnelle au stade de l’audit.
