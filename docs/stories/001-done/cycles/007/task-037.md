# Tâche 037 — Validée

fix_contrat / qa_regression

Avant, POST réel 201 documenté 200 sans type, erreurs 400 JSON interne ou corps vide. Après, ProjectDTO, Location et ETag conformes selon l’opération. Erreurs 400 des commandes annotées en application/problem+json avec InputProblem à la place de violations. Preuves build/B07/before et after (http.txt, operations.json). Test ciblé et quarkusBuild sur copies isolées, génération dans A et B, diff depuis A, 33 fichiers identiques à la copie locale (comparison.txt). Ancien client refusé par les trois contrôles TS, code 2 attendu. Commandes finales dans build/B07/final, 67 Java puis 55 ciblés, 38 Vitest. Voir codes et verification.txt. Relecture indépendante favorable sur pièces.

## Fichiers
- docs/guides/gestion-projets-actions.md
- src/main/java/org/jaalon/iacockpit/action/ActionResource.java
- src/main/java/org/jaalon/iacockpit/project/ProjectResource.java
- src/test/java/org/jaalon/iacockpit/InputValidationAssertions.java
- src/test/java/org/jaalon/iacockpit/action/ActionResourceTest.java
- src/test/java/org/jaalon/iacockpit/project/ProjectResourceTest.java
- web/src/generated/.openapi-generator/FILES
- web/src/generated/apis/ActionResourceApi.ts
- web/src/generated/apis/ProjectResourceApi.ts
- web/src/generated/docs/ActionResourceApi.md
- web/src/generated/docs/ProjectResourceApi.md
- web/src/generated/models/index.ts
- web/src/generated/runtime.ts
- web/tests/components.test.tsx
- src/main/java/org/jaalon/iacockpit/core/exception/InputProblem.java
- src/main/java/org/jaalon/iacockpit/core/exception/InputProblemFilter.java
- src/main/java/org/jaalon/iacockpit/core/exception/ReportInputProblems.java
- web/src/generated/docs/InputProblem.md
- web/src/generated/models/InputProblem.ts
- web/tests/project-contract.test.ts

## Commandes du prompt (code 0 chacune)

~~~powershell
.\gradlew.bat test --tests '*ProjectResourceTest' --tests '*ActionResourceTest'
.\gradlew.bat quarkusBuild
node --input-type=module -e "import {readFileSync} from 'node:fs'; process.env.OPENAPI_URL='data:application/json;base64,'+readFileSync('build/openapi/openapi.json').toString('base64'); await import('./web/scripts/generate-api.mjs')"
git diff --no-index -- web/src/generated (Join-Path $copieB 'web/src/generated')
.\gradlew.bat build
npm.cmd --prefix web test
npm.cmd --prefix web run check
npm.cmd --prefix web run lint
.\gradlew.bat test --tests '*ProjectResourceTest' --tests '*ActionResourceTest'
~~~
- task-037-examples-done.http
- task-037-done.md
