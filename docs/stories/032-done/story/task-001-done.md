# Tâche #001 - Story #032 - Extraire le domaine projet et composer les routes

## Contexte
- Dépend de : aucune
- Responsable : story_realisation
- Relecteur : qa_architecture
- Priorité : P1
- NFR: NFR-A-001 NFR-A-002 NFR-A-003 NFR-A-004 NFR-A-005 NFR-A-011 NFR-E-001 NFR-E-007 NFR-Q-001 NFR-Q-006 NFR-Q-007 NFR-Q-009 NFR-S-001 NFR-S-002 NFR-S-003 NFR-S-004 NFR-S-006 NFR-S-007 NFR-R-001 NFR-R-002 NFR-R-003 NFR-R-004 NFR-R-005 NFR-E-005 NFR-E-006
- Lire [story](../story.md), [conception](../conception.md), [contrôles](../qualite.md) et [protocole](../non-fonctionnel.md).

## Prompt
Appliquer AGENTS.md et CONTRIBUTING.md. JDK 25. Code, commentaires, tests et commits en anglais. Aucun commit ni publication.

C1–C3. Appliquer la conception, conserver le contrat de foundation. Étendre les contrôles de graphe, le packaging et les tests projet historiques et vides. Préserver le groupe OpenAPI ProjectResourceApi et comparer le client régénéré.

Fichiers concernés uniquement pour ce périmètre — workspace, infrastructure, src, settings.gradle.kts, build.gradle.kts, tools/verify_modules.py, ci/runner, Dockerfile, web/tests.

## Critère de fin - tests verts
Créer puis renommer un projet vide, parcourir les états et retrouver droits, liens et révisions après redémarrage. Refuser un projet interdit et une révision périmée sans écriture. Injecter une dépendance interdite dans une fixture.

Exécuter pour la partie attribuée `.\gradlew.bat verifyModules test --tests "*ProjectResourceTest"` et `python -B tools/workflow.py --story 032`. Exiger code zéro sans test désactivé. Les scénarios réels de déploiement relèvent de la seconde tâche de #028. Documenter preuves, limites et résultat utilisateur pour story-docs. Renommage par le coordinateur après revue.
