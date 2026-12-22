# Tâche 036 — Validée

fix_contrat / qa_regression

Architecture ligne 60 avant http://localhost:8080/openapi puis http://localhost:8080/q/openapi?format=json, comme le guide ligne 163 et le générateur ligne 7. Comparaison rg code 0 avant et après. Chemin par défaut documenté par https://quarkus.io/guides/openapi-swaggerui/. Ancienne adresse non testée. actionResponseContracts() exécuté seul et réussi (build/test-results/test), HTTP 200, JSON lu et projectId requis. Relecture indépendante favorable.

## Fichiers
- docs/architecture/architecture-lot-1.md

## Commandes du prompt (code 0 chacune)

~~~powershell
rg -n 'openapi' docs/architecture/architecture-lot-1.md docs/guides/gestion-projets-actions.md web/scripts/generate-api.mjs
.\gradlew.bat test --tests '*ActionResourceTest.actionResponseContracts'
~~~
- task-036-done.md
