# Tâche #007 - Story #063 : Prouver la confidentialité des journaux Jenkins

## Objectif
La recherche du témoin dans les rapports et journaux après succès et échec donne zéro occurrence. Les verdicts PASS et FAIL demeurent inchangés.

## Contexte
- NFR: NFR-S-002 NFR-Q-009
- [Story 063](../story.md), C5, [fiche S01](../validation/2026-12-28-0157-0178e43/S01.md), [qualification](../qualite.md), [protocole](../non-fonctionnel.md)
- Constats : S01
- Dépend de : Aucune
- Responsable : story_realisation
- Relecteur : qa_securite
- Priorité : P1

## Prompt
Sur mandat distinct, appliquer AGENTS.md et CONTRIBUTING.md. JDK 25. Code, commentaires, tests et messages de commit en anglais. Aucun commit, publication, changement de branche ou service personnel. Le témoin report-red injecte REPORT_CANARY dans un échec Java. La page et ses archives sont contrôlées mais la console du build rouge ne l’est pas. Les lignes 125–126 de build/suite3/candidate/build.log concernent des identifiants croisés après annulation et succès. Le succès de recovery/history.log ne suffit donc pas à exclure une divulgation dans les journaux.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| ci/test_build.py:114–117,472–491,493–558,692–693,1114–1125 | Compléter les tests si nécessaire | Prouver la confidentialité des journaux Jenkins |

### Signatures / Structures
BuildTests.test_build_checks_history, report_page(self, cluster, row), check_outputs(self, cluster, folder, row, markers). Préserver les contrats et la décision #027.

### Tests à implémenter
Sur la pile Jenkins jetable du projet, suivre le témoin positif et report-red jusqu’à leur résultat terminal. Contrôler une console non vide de chaque tentative avec un marqueur fictif effectivement présent dans les entrées de test. Vérifier également les projections et les sorties du courtier disponibles. Ne conserver ni réponse brute ni identifiant sensible.
Un échantillon synthétique contenant le marqueur fait échouer le contrôle sans le réémettre. Une console vide ou inaccessible ne vaut pas succès.

### Critère de fin - tests verts
Depuis la racine, `python -B tools/workflow.py --story 063` et `python -B -m unittest ci.test_build.BuildTests.test_build_checks_history`. Exécuter le scénario Jenkins uniquement après relecture et réservation isolée par le coordinateur. Mutualiser les scénarios communs sur la même révision. Conserver les assertions et témoins précédents. Exiger codes 0, aucune omission. Fournir preuves expurgées et limites. Renommage en task-007-done.md réservé au coordinateur après validation indépendante.

### Documentation
Transmettre à story-docs après validation les limites de lecture de Build checks pour le guide du workflow en français. Aucune documentation fonctionnelle publiée pendant cette tâche.