# Tâche 017 — Validée

fix_droits / qa_securite

Avant, 5 échecs sur 17 avec droits retirés, rejeux et actions étrangères. Après, 17 REST et 29 Java au total sans omission (build/test-results/test). Deux SELECT jusqu’à 100 liens, refus 403, propriétaire filtré sur les deux branches. Schémas 200 préservés, docs 403/404 actualisées et 31 fichiers TypeScript comparés hors URL de build. Relecture indépendante favorable.

## Fichiers
- docs/guides/gestion-projets-actions.md
- src/main/java/org/jaalon/iacockpit/action/ActionRepository.java
- src/main/java/org/jaalon/iacockpit/action/ActionResource.java
- src/main/java/org/jaalon/iacockpit/action/ActionService.java
- src/main/java/org/jaalon/iacockpit/project/ProjectResource.java
- src/main/java/org/jaalon/iacockpit/project/ProjectService.java
- src/test/java/org/jaalon/iacockpit/action/ActionResourceTest.java
- src/test/java/org/jaalon/iacockpit/gateway/ReplayAssertions.java
- src/test/java/org/jaalon/iacockpit/project/ProjectResourceTest.java
- web/src/generated/docs/ActionResourceApi.md
- web/src/generated/docs/ProjectResourceApi.md

## Commandes du prompt (code 0 chacune)

~~~powershell
.\gradlew.bat test --tests '*ActionResourceTest' --tests '*ProjectResourceTest'
.\gradlew.bat build
~~~
- task-017-examples-done.http
- task-017-done.md
