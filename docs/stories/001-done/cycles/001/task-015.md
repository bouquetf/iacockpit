# Tâche 015 — Validée

fix_contrat / qa_regression

Le contrôle avant correction rejetait les 5 signatures. Contrat et client typés, deux générations en copie isolée identiques sur 31 fichiers (un manifeste conservé). 9 ciblés, 27 Java, 12 Vitest, 15 Chromium, lint supplémentaire 0. Relecture favorable. build/m07-9ed4a0c8 et build/validation/iac-ui-3f2bfb129103/html/index.html.

## Fichiers
- docs/guides/gestion-projets-actions.md
- src/main/java/org/jaalon/iacockpit/action/ActionResource.java
- src/test/java/org/jaalon/iacockpit/action/ActionResourceTest.java
- web/src/generated/apis/ActionResourceApi.ts
- web/src/generated/docs/ActionResourceApi.md
- web/tests/e2e/ui.test.ts
- web/tests/action-contract.test.ts

## Commandes du prompt (code 0 chacune)

~~~powershell
.\gradlew.bat test --tests '*ActionResourceTest'
.\gradlew.bat build
npm.cmd --prefix web run generate:api
npm.cmd --prefix web run check
npm.cmd --prefix web test
npm.cmd --prefix web run build
powershell.exe -NoProfile -File web/scripts/validate-ui.ps1
~~~
- task-015-examples-done.http
- task-015-done.md
