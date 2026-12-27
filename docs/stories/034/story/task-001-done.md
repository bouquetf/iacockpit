# Tâche #001 - Story #034 - Relier la passerelle au modèle local

## Contexte
- Dépend de : aucune
- Responsable : story_realisation
- Relecteur : qa_securite
- Priorité : P1
- NFR: NFR-A-001 NFR-A-002 NFR-A-003 NFR-A-004 NFR-A-005 NFR-A-011 NFR-E-001 NFR-E-007 NFR-Q-001 NFR-Q-006 NFR-Q-007 NFR-Q-009 NFR-S-001 NFR-S-002 NFR-S-003 NFR-S-004 NFR-S-006 NFR-S-007 NFR-R-004 NFR-R-005 NFR-E-005 NFR-E-006
- Lire [story](../story.md), [conception](../conception.md), [contrôles](../qualite.md) et [protocole](../non-fonctionnel.md).

## Prompt
Appliquer AGENTS.md et CONTRIBUTING.md. JDK 25. Code, commentaires, tests et commits en anglais. Aucun commit ni publication.

C1–C3. Implémenter le dialogue et les mesures de la conception. Régénérer depuis le contrat. Simuler les erreurs et fournir une sonde locale reproductible pour le modèle préchargé sans modifier un service partagé. Relever le backend et la mémoire du runner par diagnostics locaux corrélés à la fenêtre de charge, distinguer pic global et mesure individuelle. Une configuration seule ne suffit pas.

Fichiers concernés uniquement pour ce périmètre — src, build.gradle.kts, compose.yaml, web/src, web/tests, web/scripts, web/openapi, tools.

## Critère de fin - tests verts
Dialogue français sans Internet, refus de droit, panne et délai dépassé, deux requêtes simultanées. Vérifier les destinations et l’absence de sentinelle sensible dans les traces. Corréler temps, mémoire et backend réellement observé aux diagnostics locaux.

Exécuter pour la partie attribuée `.\gradlew.bat test --tests "*LocalChat*" et npm.cmd --prefix web run check` et `python -B tools/workflow.py --story 034`. Exiger code zéro sans test désactivé. Les scénarios réels de déploiement relèvent de la seconde tâche de #028. Documenter preuves, limites et résultat utilisateur pour story-docs. Renommage par le coordinateur après revue.
