# Tâche 038 — Validée

fix_contrat / qa_regression

Avant, serveur conforme mais deux tests de publication en échec et quatre directives TS2578 inutilisées. Après, If-Match obligatoire sur les deux PATCH, ajout et retrait de lien. Test négatif en copie, quatre TS2345 (code 2 attendu). Contrats test et production comparés. 59 tests ciblés, 71 Java, 38 Vitest. Génération en A et B, comparaisons des 33 fichiers entre copies et client livré identiques. Preuves build/M28/parameters.json, negative.log, omissions.log, *.code et work/build/test-results/test. Relecture indépendante favorable sur pièces.

## Fichiers
- docs/guides/gestion-projets-actions.md
- src/main/java/org/jaalon/iacockpit/action/ActionResource.java
- src/main/java/org/jaalon/iacockpit/project/ProjectResource.java
- src/test/java/org/jaalon/iacockpit/InputValidationAssertions.java
- src/test/java/org/jaalon/iacockpit/action/ActionResourceTest.java
- src/test/java/org/jaalon/iacockpit/project/ProjectResourceTest.java
- web/src/generated/apis/ActionResourceApi.ts
- web/src/generated/apis/ProjectResourceApi.ts
- web/src/generated/docs/ActionResourceApi.md
- web/src/generated/docs/ProjectResourceApi.md
- web/tests/action-contract.test.ts
- web/tests/project-contract.test.ts

## Commandes du prompt (code 0 chacune)

~~~powershell
.\gradlew.bat test --tests '*ProjectResourceTest' --tests '*ActionResourceTest'
.\gradlew.bat quarkusBuild
node --input-type=module -e "import {readFileSync} from 'node:fs'; process.env.OPENAPI_URL='data:application/json;base64,'+readFileSync('build/openapi/openapi.json').toString('base64'); await import('./web/scripts/generate-api.mjs')"
git diff --no-index -- (Join-Path $copieA web/src/generated) (Join-Path $copieB web/src/generated)
git diff --no-index -- web/src/generated (Join-Path $copieA web/src/generated)
.\gradlew.bat build
npm.cmd --prefix web test
npm.cmd --prefix web run check
npm.cmd --prefix web run lint
~~~
- task-038-examples-done.http
- task-038-done.md
