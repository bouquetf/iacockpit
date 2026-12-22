# Tâche 023 — Validée

fix_outillage / qa_statique

Avant, 7 alertes dont 2 de production. Après retrait du routeur inutilisé et mises à jour Vite et Vitest, npm audit complet et --omit=dev à zéro (build/validation/m15-023). 16 tests Vitest, modules du bundle vérifiés. Premier essai Docker TS2339 du nouveau test résolu, 17 Chromium réussis (build/validation/iac-ui-e28cd59dd4e3). Installation et contrôles npm répétés à la racine pour Gradle, avertissements whatwg-encoding et allowScripts OpenAPI/esbuild. Relecture favorable.

## Fichiers
- docs/guides/gestion-projets-actions.md
- web/package-lock.json
- web/package.json
- web/vite.config.ts
- web/tests/dependencies.test.ts

## Commandes du prompt (code 0 chacune)

~~~powershell
npm.cmd --prefix web ci
npm.cmd --prefix web run check
npm.cmd --prefix web run lint
npm.cmd --prefix web test
npm.cmd --prefix web run build
powershell.exe -NoProfile -File web/scripts/validate-ui.ps1
~~~
- task-023-done.md
