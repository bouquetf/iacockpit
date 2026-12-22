# Tâche 008 — Validée

fix_backend / qa_robustesse

Avant 2 échecs (200 divergent, mauvaise révision). 13 tests ciblés, 25 Java réussis. Relecture favorable après contrôle PostgreSQL Compose après redémarrage, statuts, corps, Location, ETag et audit identiques pour créations, PATCH, ajout et retrait de liens, 409 divergent. build/validation/loop008-links-restart.txt. En-têtes historiques non reconstituables pour certains liens. Longueur maximale de clé à examiner en audit.

## Fichiers
- docs/guides/gestion-projets-actions.md
- src/main/java/org/jaalon/iacockpit/action/ActionResource.java
- src/main/java/org/jaalon/iacockpit/action/ActionService.java
- src/main/java/org/jaalon/iacockpit/core/idempotency/IdempotencyService.java
- src/main/java/org/jaalon/iacockpit/core/idempotency/IdempotentResult.java
- src/main/java/org/jaalon/iacockpit/project/ProjectResource.java
- src/main/java/org/jaalon/iacockpit/project/ProjectService.java
- src/test/java/org/jaalon/iacockpit/action/ActionResourceTest.java
- src/test/java/org/jaalon/iacockpit/project/ProjectResourceTest.java

## Commandes du prompt (code 0 chacune)

~~~powershell
.\gradlew.bat test --tests '*ActionResourceTest' --tests '*ProjectResourceTest'
.\gradlew.bat build
~~~
- task-008-examples-done.http
- task-008-done.md
