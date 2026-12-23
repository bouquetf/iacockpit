# Tâche 006 — Validée

fix_droits / qa_securite

Rejeu inter-acteurs reproduit (201 et 500, tests code 1). Refus 403/404 après contrôle des droits et du propriétaire. V1.3 conserve mais refuse les anciennes clés non attribuables. 9 tests ciblés puis 21 Java réussis, XML build/test-results/test. Relecture favorable, code build 0 confirmé. Migration historique simulée.

## Fichiers
- docs/guides/gestion-projets-actions.md
- src/main/java/org/jaalon/iacockpit/action/ActionService.java
- src/main/java/org/jaalon/iacockpit/core/idempotency/IdempotencyKey.java
- src/main/java/org/jaalon/iacockpit/core/idempotency/IdempotencyService.java
- src/main/java/org/jaalon/iacockpit/project/ProjectService.java
- src/test/java/org/jaalon/iacockpit/action/ActionResourceTest.java
- src/test/java/org/jaalon/iacockpit/project/ProjectResourceTest.java
- src/main/resources/db/migration/V1.3.0__idempotency_actor.sql
- src/test/java/org/jaalon/iacockpit/gateway/ReplayAssertions.java

## Commandes du prompt (code 0 chacune)

~~~powershell
.\gradlew.bat test --tests '*ActionResourceTest' --tests '*ProjectResourceTest'
.\gradlew.bat build
~~~
- task-006-examples-done.http
- task-006-done.md
