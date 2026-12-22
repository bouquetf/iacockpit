# Tâche 022 — Validée

fix_backend / qa_robustesse

Avant, promotion 200 avec lien persistant et liaison concurrente 500. Après, promotion conflictuelle 409, concurrence 412 et un seul rôle quel que soit le gagnant. Pas de modification des anciennes données. 38 REST et 50 Java sans omission (build/test-results/test). Client vérifié hors URL de build. Relecture favorable sous réserve du build validé.

## Fichiers
- docs/guides/gestion-projets-actions.md
- docs/stories/001/story/task-022-examples.http
- src/main/java/org/jaalon/iacockpit/action/ActionResource.java
- src/main/java/org/jaalon/iacockpit/action/ActionService.java
- src/test/java/org/jaalon/iacockpit/action/ActionResourceTest.java
- web/src/generated/docs/ActionResourceApi.md

## Commandes du prompt (code 0 chacune)

~~~powershell
.\gradlew.bat test --tests '*ActionResourceTest' --tests '*ProjectResourceTest'
.\gradlew.bat build
~~~
- task-022-examples-done.http
- task-022-done.md
