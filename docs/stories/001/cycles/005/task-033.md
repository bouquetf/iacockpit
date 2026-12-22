# Tâche 033 — Validée

fix_backend / qa_robustesse

Avant, deux réponses 500 et champ non requis dans OpenAPI. Après, 400 sans lien, audit ni changement de révision, puis 204 avec la même clé. 36 ciblés (build/m24/before.xml et after.xml), 63 Java (build/test-results/test), 34 Vitest. Deux générations identiques, modèle TypeScript aligné, URL et manifeste conservés. Relecture favorable sous réserve du build et des codes npm confirmés.

## Fichiers
- docs/guides/gestion-projets-actions.md
- src/main/java/org/jaalon/iacockpit/action/ActionProjectLinkRequest.java
- src/test/java/org/jaalon/iacockpit/action/ActionResourceTest.java
- web/src/generated/models/ActionProjectLinkRequest.ts

## Commandes du prompt (code 0 chacune)

~~~powershell
.\gradlew.bat test --tests '*ActionResourceTest'
.\gradlew.bat build
npm.cmd --prefix web run check
npm.cmd --prefix web test
~~~
- task-033-examples-done.http
- task-033-done.md
