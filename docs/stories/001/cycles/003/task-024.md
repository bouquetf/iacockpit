# Tâche 024 — Validée

fix_backend / qa_robustesse

Avant, deux réponses 500 concurrentes sur ajout et suppression (23/25). Reprise après première relecture pour les refus entre lectures 409/404 (26/28). Après, un 204 et un 412, un audit, une révision et rejeu stable dans les deux ordres, refus légitimes conservés. Preuves build/validation/M16*.xml et build/test-results/test. 28 ciblés et 55 Java, seconde relecture favorable sous réserve des deux codes 0 confirmés. Port et manifeste préexistants du client inchangés.

## Fichiers
- docs/guides/gestion-projets-actions.md
- src/main/java/org/jaalon/iacockpit/action/ActionResource.java
- src/main/java/org/jaalon/iacockpit/action/ActionService.java
- src/test/java/org/jaalon/iacockpit/action/ActionResourceTest.java
- web/src/generated/docs/ActionResourceApi.md

## Commandes du prompt (code 0 chacune)

~~~powershell
.\gradlew.bat test --tests '*ActionResourceTest'
.\gradlew.bat build
~~~
- task-024-examples-done.http
- task-024-done.md
