# Tâche #001 - Story #033 - Isoler le module historique

## Contexte
- Dépend de : aucune
- Responsable : story_realisation
- Relecteur : qa_regression
- Priorité : P1
- NFR: NFR-A-001 NFR-A-002 NFR-A-003 NFR-A-004 NFR-A-005 NFR-A-011 NFR-E-001 NFR-E-007 NFR-Q-001 NFR-Q-006 NFR-Q-007 NFR-Q-009 NFR-S-001 NFR-S-002 NFR-S-003 NFR-S-004 NFR-S-006 NFR-S-007 NFR-R-001 NFR-R-002 NFR-R-003 NFR-R-004 NFR-R-005 NFR-E-005 NFR-E-006
- Lire [story](../story.md), [conception](../conception.md), [contrôles](../qualite.md) et [protocole](../non-fonctionnel.md).

## Prompt
Appliquer AGENTS.md et CONTRIBUTING.md. JDK 25. Code, commentaires, tests et commits en anglais. Aucun commit ni publication.

C1–C3. Conserver les adaptateurs partagés dans le serveur si nécessaire en attendant la composition de #032. Inventorier tous les champs et liens. Étendre les preuves sur base peuplée, vérifier le client inchangé. Tester les refus identiques côté action et projet, y compris au rejeu après révocation. Préserver les lectures groupées.

Fichiers concernés uniquement pour ce périmètre — legacy-actions, src, settings.gradle.kts, build.gradle.kts, tools/verify_modules.py, ci/runner, Dockerfile, web/tests, docs/stories/033/inventaire.md.

## Critère de fin - tests verts
Modifier une action partagée entre deux projets sur base peuplée, rejouer la mutation, redémarrer, comparer réponses, états, planification, liens, clés de rejeu et journal. Comparer client régénéré et graphe.

Exécuter pour la partie attribuée `.\gradlew.bat verifyModules test --tests "*ActionResourceTest"` et `python -B tools/workflow.py --story 033`. Exiger code zéro sans test désactivé. Les scénarios réels de déploiement relèvent de la seconde tâche de #028. Documenter preuves, limites et résultat utilisateur pour story-docs. Renommage par le coordinateur après revue.
