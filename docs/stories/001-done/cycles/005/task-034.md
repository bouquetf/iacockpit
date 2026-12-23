# Tâche 034 — Validée

fix_backend / qa_robustesse

Avant, deux INSERT avant contrôle de version et réponses 200/500. Après, deux UPDATE versionnés avant un seul INSERT, 200/412, une révision, un audit, fuseau gagnant et rejeu stable. Test concurrent ciblé code 1 puis 0 (build/M25-before.xml et M25-after.xml), 37 tests action puis 64 Java (build/test-results/test). Relecture favorable sous réserve des codes Gradle confirmés.

## Fichiers
- docs/guides/gestion-projets-actions.md
- src/main/java/org/jaalon/iacockpit/action/ActionService.java
- src/test/java/org/jaalon/iacockpit/ConcurrentPatchAssertions.java
- src/test/java/org/jaalon/iacockpit/action/ActionResourceTest.java

## Commandes du prompt (code 0 chacune)

~~~powershell
.\gradlew.bat test --tests '*ActionResourceTest'
.\gradlew.bat build
~~~
- task-034-examples-done.http
- task-034-done.md
