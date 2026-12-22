# Tâche 021 — Validée

fix_backend / qa_robustesse

Avant, 11 erreurs 500 et 3 blancs acceptés. Après, 400 sans écriture, clé ni audit. Bornes 255/256 et omission PATCH vérifiées, null explicite hors matrice. 35 REST, 47 Java (build/test-results/test), npm.cmd --prefix web run check et npm.cmd --prefix web test code 0, 15 Vitest. Cinq fichiers générés synchronisés, serveur et manifeste préexistants conservés. Relecture favorable sous réserve du build validé.

## Fichiers
- docs/guides/gestion-projets-actions.md
- src/main/java/org/jaalon/iacockpit/action/ActionCreateRequest.java
- src/main/java/org/jaalon/iacockpit/action/ActionPatchRequest.java
- src/main/java/org/jaalon/iacockpit/action/ActionResource.java
- src/main/java/org/jaalon/iacockpit/project/ProjectCreateRequest.java
- src/main/java/org/jaalon/iacockpit/project/ProjectPatchRequest.java
- src/main/java/org/jaalon/iacockpit/project/ProjectResource.java
- src/test/java/org/jaalon/iacockpit/action/ActionResourceTest.java
- src/test/java/org/jaalon/iacockpit/project/ProjectResourceTest.java
- web/src/generated/apis/ActionResourceApi.ts
- web/src/generated/apis/ProjectResourceApi.ts
- web/src/generated/docs/ActionResourceApi.md
- web/src/generated/docs/ProjectResourceApi.md
- web/src/generated/models/ActionCreateRequest.ts
- src/main/java/org/jaalon/iacockpit/core/idempotency/IdempotencyKeys.java
- src/test/java/org/jaalon/iacockpit/InputValidationAssertions.java

## Commandes du prompt (code 0 chacune)

~~~powershell
.\gradlew.bat test --tests '*ActionResourceTest' --tests '*ProjectResourceTest'
.\gradlew.bat build
~~~
- task-021-examples-done.http
- task-021-done.md
