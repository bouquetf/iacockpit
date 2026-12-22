# Tâche 026 — Validée

fix_backend / qa_robustesse

Avant, 6 erreurs 500 à 51 caractères. Après, refus 400 sans écriture sur les trois champs en POST et PATCH, réemploi de la clé et de la révision à 50, conservation après renommage. 34 ciblés et 61 Java (build/M18-before.xml, build/M18-after.xml, build/test-results/test). OpenAPI aligné, modèles client inchangés hors écarts préexistants d’URL et manifeste. Relecture favorable, code du build confirmé par l’auteur.

## Fichiers
- docs/guides/gestion-projets-actions.md
- src/main/java/org/jaalon/iacockpit/action/ActionCreateRequest.java
- src/main/java/org/jaalon/iacockpit/action/ActionPatchRequest.java
- src/main/java/org/jaalon/iacockpit/action/ActionPlanningDTO.java
- src/test/java/org/jaalon/iacockpit/action/ActionResourceTest.java

## Commandes du prompt (code 0 chacune)

~~~powershell
.\gradlew.bat test --tests '*ActionResourceTest'
.\gradlew.bat build
~~~
- task-026-examples-done.http
- task-026-done.md
