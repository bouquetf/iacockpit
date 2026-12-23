# Tâche 020 — Validée

fix_backend / qa_robustesse

Avant, deux PATCH concurrents en échec 500 sur 19 tests. Après, seul le conflit optimiste après rollback devient 412. Un gagnant, un audit, une révision, rejeu et reprise vérifiés. 19 REST, 31 Java au total (build/test-results/test). Avis indépendant favorable sous réserve du build, confirmé vert.

## Fichiers
- docs/guides/gestion-projets-actions.md
- src/main/java/org/jaalon/iacockpit/action/ActionResource.java
- src/main/java/org/jaalon/iacockpit/project/ProjectResource.java
- src/test/java/org/jaalon/iacockpit/action/ActionResourceTest.java
- src/test/java/org/jaalon/iacockpit/project/ProjectResourceTest.java
- src/test/java/org/jaalon/iacockpit/ConcurrentPatchAssertions.java

## Commandes du prompt (code 0 chacune)

~~~powershell
.\gradlew.bat test --tests '*ActionResourceTest' --tests '*ProjectResourceTest'
.\gradlew.bat build
~~~
- task-020-examples-done.http
- task-020-done.md
