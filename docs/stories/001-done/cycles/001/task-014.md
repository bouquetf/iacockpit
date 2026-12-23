# Tâche 014 — Validée

fix_backend / qa_performance

1/10/100 liens sur PostgreSQL isolé, 6/24/204 instructions SQL avant, 2/2/2 après. Guide et build/test-results/test. 8 tests ciblés, 26 Java, relecture favorable, codes Gradle confirmés. Latence non mesurée.

## Fichiers
- docs/guides/gestion-projets-actions.md
- src/main/java/org/jaalon/iacockpit/action/ActionProjectLinkRepository.java
- src/main/java/org/jaalon/iacockpit/action/ActionRepository.java
- src/main/java/org/jaalon/iacockpit/action/ActionService.java
- src/test/java/org/jaalon/iacockpit/action/ActionResourceTest.java

## Commandes du prompt (code 0 chacune)

~~~powershell
.\gradlew.bat test --tests '*ActionResourceTest'
.\gradlew.bat build
~~~
- task-014-examples-done.http
- task-014-done.md
